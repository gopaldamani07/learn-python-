
let numbers = [45, 12, 89, 34, 67, 5, 100];

let largest = numbers[0];
let smallest = numbers[0];

for (let i = 1; i < numbers.length; i++) {

    if (numbers[i] > largest) {
        largest = numbers[i];
    }

    if (numbers[i] < smallest) {
        smallest = numbers[i];
    }
}

console.log("Array:", numbers);
console.log("Largest Number:", largest);
console.log("Smallest Number:", smallest);
console.log("Total Elements:", numbers.length);
