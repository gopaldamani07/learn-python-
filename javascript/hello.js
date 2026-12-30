
let str = "JavaScript";

let reversed = "";

console.log("Original String:", str);

for (let i = str.length - 1; i >= 0; i--) {
    reversed = reversed + str[i];
}

console.log("Reversed String:", reversed);
console.log("Original Length:", str.length);
console.log("Reversed Length:", reversed.length);
