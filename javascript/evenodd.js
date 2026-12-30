
let numbers = [10, 15, 20, 25, 30, 35, 40];

let evenNumbers = [];
let oddNumbers = [];

for (let i = 0; i < numbers.length; i++) {

    if (numbers[i] % 2 === 0) {
        evenNumbers.push(numbers[i]);
    } else {
        oddNumbers.push(numbers[i]);
    }
}

console.log("Original Array:", numbers);
console.log("Even Numbers:", evenNumbers);
console.log("Odd Numbers:", oddNumbers);

console.log("Total Even Numbers:", evenNumbers.length);
console.log("Total Odd Numbers:", oddNumbers.length);
