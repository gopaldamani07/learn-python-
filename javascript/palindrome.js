
let str = "Madam";

let original = str.toLowerCase().replaceAll(" ", "");

let reversed = "";

for (let i = original.length - 1; i >= 0; i--) {

    reversed = reversed + original[i];
}

console.log("Original String:", str);
console.log("Processed String:", original);
console.log("Reversed String:", reversed);

if (original === reversed) {

    console.log("It is a Palindrome");

} else {

    console.log("It is not a Palindrome");
}
