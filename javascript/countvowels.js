
let str = "JavaScript Programming";

let vowels = 0;
let consonants = 0;

str = str.toLowerCase();

for (let i = 0; i < str.length; i++) {

    let ch = str[i];

    if (ch >= "a" && ch <= "z") {

        if (
            ch === "a" ||
            ch === "e" ||
            ch === "i" ||
            ch === "o" ||
            ch === "u"
        ) {
            vowels++;
        } else {
            consonants++;
        }
    }
}

console.log("String:", str);
console.log("Total Vowels:", vowels);
console.log("Total Consonants:", consonants);
console.log("Total Letters:", vowels + consonants);
