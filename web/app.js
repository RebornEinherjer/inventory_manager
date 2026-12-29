const products = [{ "name": "Eraser", "price": 1, "stock": 50, "category": "Miscellaneous" },
{ "name": "Pencil", "price": 0.5, "stock": 120, "category": "Stationery" },
{ "name": "Notebook", "price": 3, "stock": 2, "category": "Stationery" }
]
function createCell(text) {
    const newCell = document.createElement("td");
    newCell.textContent = text;
    return newCell;
}

function createNumberCell(text) {
    const numberCell = createCell(text);
    numberCell.classList.add("number");
    return numberCell;
}

function formatPrice(price) {
    return price.toLocaleString("en-US", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
    });
}

function isLowStock(stock) {
    return stock <= 3
}


for (const item of products) {
    const row = document.createElement("tr");
    document.querySelector("tbody").append(row);
    const stockCell = createNumberCell(item.stock);
    row.append(createCell(item.name));
    row.append(createCell(item.category));
    if (isLowStock(item.stock)) {
        stockCell.classList.add("low-stock");
    } 
    row.append(stockCell);
    row.append(createNumberCell(formatPrice(item.price)));
}

