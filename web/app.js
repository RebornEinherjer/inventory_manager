const products = [{"name": "Eraser", "price": 1, "stock": 50, "category": "Miscellaneous"}, 
    {"name": "Pencil", "price": 0.5, "stock": 120, "category": "Stationery"},
    {"name": "Notebook", "price": 3, "stock": 2, "category": "Stationery"}
]
function createCell(text){
    const newCell = document.createElement("td");
    newCell.textContent = text;
    return newCell;
}

function createNumberCell(text){
    const numberCell = createCell(text);
    numberCell.classList.add("number");
    return numberCell;
}

for (const item of products){
    const row = document.createElement("tr");
    document.querySelector("tbody").append(row);
    row.append(createCell(item.name));
    row.append(createCell(item.category));
    row.append(createNumberCell(item.stock));
    row.append(createNumberCell(item.price));
}

 