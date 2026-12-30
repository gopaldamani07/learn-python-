import os
from datetime import datetime, timedelta, timezone
from typing import Optional
from contextlib import contextmanager

import mysql.connector
from mysql.connector import IntegrityError
from dotenv import load_dotenv

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, model_validator


load_dotenv()


SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30



def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "team_api"),
    )


@contextmanager
def db_cursor(commit=False):
    """
    Open a MySQL connection and cursor.
    Commit successful write operations when commit=True.
    Roll back when an exception occurs.
    Always close the cursor and connection.
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        yield conn, cur

        if commit:
            conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)

bearer_scheme = HTTPBearer()

app = FastAPI(title="Auth + Teams API")


class SignupRequest(BaseModel):
    username: str
    password: str
    confirm_password: str

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class LoginRequest(BaseModel):
    username: str
    password: str


class TeamCreate(BaseModel):
    name: str
    description: Optional[str] = None



TEAM_COLUMNS = "id, name, description, owner, created_at"


def user_to_dict(row):
    return {
        "id": row[0],
        "username": row[1],
        "created_at": row[2],
    }


def team_to_dict(row):
    return {
        "id": row[0],
        "name": row[1],
        "description": row[2],
        "owner": row[3],
        "created_at": row[4],
    }


def create_access_token(username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=TOKEN_EXPIRE_MINUTES
    )

    return jwt.encode(
        {"sub": username, "exp": expire},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )





def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    """Validate the JWT token and return the logged-in username."""

    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
    except JWTError:
        raise credentials_error

    username = payload.get("sub")

    if username is None:
        raise credentials_error

    # Verify that the user still exists in MySQL
    with db_cursor() as (conn, cur):
        cur.execute(
            "SELECT 1 FROM users WHERE username = %s",
            (username,),
        )
        row = cur.fetchone()

    if row is None:
        raise credentials_error

    return username


def get_own_team(cur, team_id: int, username: str):
    """
    Return a team if it exists and belongs to the user.
    Raise 404 if the team does not exist.
    Raise 403 if it belongs to another user.
    """

    cur.execute(
        f"SELECT {TEAM_COLUMNS} FROM teams WHERE id = %s",
        (team_id,),
    )

    row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Team not found",
        )

    if row[3] != username:
        raise HTTPException(
            status_code=403,
            detail="You can only change your own teams",
        )

    return row


@app.post("/signup", status_code=201)
def signup(user: SignupRequest):
    hashed_password = pwd_context.hash(user.password)

    try:
        with db_cursor(commit=True) as (conn, cur):
            cur.execute(
                """
                INSERT INTO users (username, hashed_password)
                VALUES (%s, %s)
                """,
                (user.username, hashed_password),
            )

            # MySQL AUTO_INCREMENT generates the user ID
            user_id = cur.lastrowid

            cur.execute(
                """
                SELECT id, username, created_at
                FROM users
                WHERE id = %s
                """,
                (user_id,),
            )

            row = cur.fetchone()

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Username already taken",
        )

    return user_to_dict(row)


@app.post("/login")
def login(user: LoginRequest):
    with db_cursor() as (conn, cur):
        cur.execute(
            """
            SELECT hashed_password
            FROM users
            WHERE username = %s
            """,
            (user.username,),
        )

        row = cur.fetchone()

    if row is None or not pwd_context.verify(user.password, row[0]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "bearer_token": create_access_token(user.username)
    }



@app.post("/teams", status_code=201)
def create_team(
    team: TeamCreate,
    username: str = Depends(get_current_user),
):
    with db_cursor(commit=True) as (conn, cur):
        cur.execute(
            """
            INSERT INTO teams (name, description, owner)
            VALUES (%s, %s, %s)
            """,
            (team.name, team.description, username),
        )

        # MySQL generates the team ID
        team_id = cur.lastrowid

        cur.execute(
            f"""
            SELECT {TEAM_COLUMNS}
            FROM teams
            WHERE id = %s
            """,
            (team_id,),
        )

        row = cur.fetchone()

    return team_to_dict(row)



@app.get("/teams", dependencies=[Depends(get_current_user)])
def list_teams():
    with db_cursor() as (conn, cur):
        cur.execute(
            f"SELECT {TEAM_COLUMNS} FROM teams ORDER BY id"
        )
        rows = cur.fetchall()

    return [team_to_dict(row) for row in rows]



@app.get("/teams/search", dependencies=[Depends(get_current_user)])
def search_teams(name: str):
    with db_cursor() as (conn, cur):
        cur.execute(
            f"""
            SELECT {TEAM_COLUMNS}
            FROM teams
            WHERE LOWER(name) LIKE LOWER(%s)
            ORDER BY id
            """,
            (f"%{name}%",),
        )

        rows = cur.fetchall()

    return [team_to_dict(row) for row in rows]


@app.get("/teams/{team_id}", dependencies=[Depends(get_current_user)])
def get_team(team_id: int):
    with db_cursor() as (conn, cur):
        cur.execute(
            f"SELECT {TEAM_COLUMNS} FROM teams WHERE id = %s",
            (team_id,),
        )

        row = cur.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Team not found",
        )

    return team_to_dict(row)


# --------------------------------------------------
# Update Team
# --------------------------------------------------

@app.put("/teams/{team_id}")
def update_team(
    team_id: int,
    team: TeamCreate,
    username: str = Depends(get_current_user),
):
    with db_cursor(commit=True) as (conn, cur):
        # Verify ownership before allowing changes
        get_own_team(cur, team_id, username)

        cur.execute(
            """
            UPDATE teams
            SET name = %s, description = %s
            WHERE id = %s
            """,
            (team.name, team.description, team_id),
        )

        cur.execute(
            f"SELECT {TEAM_COLUMNS} FROM teams WHERE id = %s",
            (team_id,),
        )

        row = cur.fetchone()

    return team_to_dict(row)


@app.delete("/teams/{team_id}", status_code=204)
def delete_team(
    team_id: int,
    username: str = Depends(get_current_user),
):
    with db_cursor(commit=True) as (conn, cur):
        # Only the owner can delete a team
        get_own_team(cur, team_id, username)

        cur.execute(
            "DELETE FROM teams WHERE id = %s",
            (team_id,),
        )

    return None