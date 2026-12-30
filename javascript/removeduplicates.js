
let numbers = [10, 20, 10, 30, 40, 20, 50, 30];

let result = [];

for (let i = 0; i < numbers.length; i++) {

    let duplicate = false;

    for (let j = 0; j < result.length; j++) {

        if (numbers[i] === result[j]) {
            duplicate = true;
            break;
        }
    }

    if (duplicate === false) {
        result.push(numbers[i]);
    }
}

console.log("Original Array:", numbers);
console.log("After Removing Duplicates:", result);
console.log("Original Length:", numbers.length);
console.log("New Length:", result.length);
