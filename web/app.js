let allProducts = [];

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
    allProducts = await response.json();
    showProducts(allProducts);

}

function showProducts(productList) {
    const tableBody = document.querySelector("tbody");
    tableBody.replaceChildren();
    const note = document.querySelector(".no-products");
    if (productList.length === 0) {
        note.hidden = false;
        if (allProducts.length === 0) {
            note.textContent = "No products yet";
        } else {
            note.textContent = `No products match "${searchInput.value}"`;
        }

    } else {
        note.hidden = true;
    }
    for (const item of productList) {
        const row = document.createElement("tr");
        tableBody.append(row);
        const stockCell = createNumberCell(item.stock);
        row.append(createCell(item.name));
        row.append(createCell(item.category));
        if (item.stock === 0) {
            stockCell.classList.add("out-of-stock")

        } else if (isLowStock(item.stock)) {
            stockCell.classList.add("low-stock");
        }
        row.append(stockCell);
        row.append(createNumberCell(formatPrice(item.price)));
    }
}


const searchInput = document.querySelector(".product-search");

searchInput.addEventListener("input", searchProducts);

function searchProducts() {
    const inInventory = allProducts.filter(matchesSearch);
    showProducts(inInventory);

}



function matchesSearch(product) {
    const userInput = searchInput.value.toLocaleLowerCase()
    return product.name.toLocaleLowerCase().includes(userInput) || product.category.toLocaleLowerCase().includes(userInput)
}


loadProducts();
