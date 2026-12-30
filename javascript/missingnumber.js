
let numbers = [1, 2, 3, 5, 6, 7, 8];

let n = numbers.length + 1;

let expectedSum = (n * (n + 1)) / 2;

let actualSum = 0;

for (let i = 0; i < numbers.length; i++) {

    actualSum = actualSum + numbers[i];
}

let missingNumber = expectedSum - actualSum;

console.log("Original Array:", numbers);
console.log("Expected Sum:", expectedSum);
console.log("Actual Sum:", actualSum);
console.log("Missing Number:", missingNumber);
