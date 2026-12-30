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
    return stock <= 3;
}
async function loadProducts() {
    const response = await fetch("/products");
    const apiProducts = await response.json();
    showProducts(apiProducts);
    
}

function showProducts(productList) {
    const tableBody = document.querySelector("tbody");
    tableBody.replaceChildren();
    const note = document.querySelector(".no-products");
    if (productList.length === 0){
        note.hidden = false;
    } else{
        note.hidden = true;
    }
    for (const item of productList) {
        const row = document.createElement("tr");
        tableBody.append(row);
        const stockCell = createNumberCell(item.stock);
        row.append(createCell(item.name));
        row.append(createCell(item.category));
        if (isLowStock(item.stock)) {
            stockCell.classList.add("low-stock");
        }
        row.append(stockCell);
        row.append(createNumberCell(formatPrice(item.price)));
    }
}

loadProducts();