// ----- 1. Shared data and page elements -----

let allProducts = [];
let productToDelete = "";
let deletedProduct = "";
let productToEdit = "";

const searchInput = document.querySelector(".product-search");
const pageError = document.querySelector(".page-error");

const addDialog = document.querySelector(".add-dialog");
const addProductForm = document.querySelector(".add-product-form");
const formError = document.querySelector(".form-error");

const deleteDialog = document.querySelector(".delete-dialog");
const deleteTitle = document.querySelector(".delete-title");

const notice = document.querySelector(".notice");
const noticeText = document.querySelector(".notice-text");

const editDialog = document.querySelector(".edit-dialog");
const editProductForm = document.querySelector(".edit-product-form");

const editError = document.querySelector(".edit-error");

// ----- 2. Small helpers -----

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

function showPageError(message) {
    pageError.textContent = message;
    pageError.hidden = false;
}

// Sends a change to the API. Returns the error message, or "" if it went well
async function sendRequest(url, options) {
    try {
        const response = await fetch(url, options);
        if (response.ok) {
            return "";
        }
        const error = await response.json();
        if (Array.isArray(error.detail)) {
            return "Please check the fields";
        }
        return error.detail;
    } catch {
        return "Could not connect to the server";
    }
}


// ----- 3. Load and show the products -----

async function loadProducts() {
    try {
        const response = await fetch("/products");
        allProducts = await response.json();
        pageError.hidden = true;
        searchProducts();
    } catch {
        showPageError("Could not load the products");
    }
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
        const stockCell = createCell("");
        stockCell.classList.add("stock-cell");
        stockCell.append(
            createStockButton("-", item.name, -1),
            createStockInput(item.name, item.stock),
            createStockButton("+", item.name, 1),
        );
        if (item.stock === 0) {
            stockCell.classList.add("out-of-stock");
        } else if (isLowStock(item.stock)) {
            stockCell.classList.add("low-stock");
        }

        const actionsCell = createCell("");
        actionsCell.classList.add("actions-cell");
        actionsCell.append(createEditButton(item), createDeleteButton(item.name));

        const row = document.createElement("tr");

        const categoryCell = createCell(item.category);
        categoryCell.classList.add("category-cell");
        row.append(createCell(item.name));
        row.append(categoryCell);
        row.append(stockCell);
        row.append(createNumberCell(formatPrice(item.price)));
        row.append(actionsCell);
        tableBody.append(row);
    }
}


// ----- 4. Search -----

function matchesSearch(product) {
    const userInput = searchInput.value.trim().toLocaleLowerCase();
    return product.name.toLocaleLowerCase().includes(userInput)
        || product.category.toLocaleLowerCase().includes(userInput);
}

function searchProducts() {
    const inInventory = allProducts.filter(matchesSearch);
    showProducts(inInventory);
}


// ----- 5. Change the stock -----

function createStockButton(text, name, quantity) {
    const button = document.createElement("button");
    button.textContent = text;
    if (quantity > 0) {
        button.ariaLabel = `Add one ${name}`;
    } else {
        button.ariaLabel = `Remove one ${name}`;
    }
    button.classList.add("stock-button");
    button.addEventListener("click", () => changeStock(name, quantity));
    return button;
}

function createStockInput(name, stock) {
    const input = document.createElement("input");
    input.required = true;
    input.min = 0;
    input.max = 1000000;
    input.value = stock;
    input.type = "number";
    input.ariaLabel = `Stock of ${name}`;
    input.classList.add("stock-input");
    input.addEventListener("change", () => {
        if (input.checkValidity()) {
            changeStock(name, Number(input.value) - stock);
        } else {
            input.value = stock;
        }
    });
    return input;
}

async function changeStock(name, quantity) {
    const url = `/products/${encodeURIComponent(name)}/stock`;
    const error = await sendRequest(url, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ quantity: quantity }),
    });
    if (error === "") {
        loadProducts();
    } else {
        searchProducts();    // draws the saved stock again
        showPageError(error);
    }
}


// ----- 6. Add a product -----

function openAddProduct() {
    addProductForm.reset();
    formError.hidden = true;
    addDialog.showModal();
}

function closeAddProduct() {
    addDialog.close();
}

async function addProduct(event) {
    event.preventDefault();
    formError.hidden = true;

    const data = new FormData(addProductForm);
    const toAdd = {
        name: data.get("name"),
        category: data.get("category"),
        stock: Number(data.get("stock")),
        price: Number(data.get("price")),
    };

    const error = await sendRequest("/products", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(toAdd),
    });
    if (error === "") {
        loadProducts();
        closeAddProduct();
    } else {
        formError.textContent = error;
        formError.hidden = false;
    }
}


// ----- 7. Delete a product and undo it -----

function createDeleteButton(name) {
    const button = document.createElement("button");
    button.textContent = "Delete";
    button.ariaLabel = `Delete ${name}`;
    button.classList.add("delete-button");
    button.addEventListener("click", () => openDeleteDialog(name));
    return button;
}

function openDeleteDialog(name) {
    productToDelete = name;
    deleteTitle.textContent = `Delete "${name}"?`;
    deleteDialog.showModal();
}

function closeDeleteDialog() {
    deleteDialog.close();
}

function confirmDelete() {
    deleteProduct(productToDelete);
    closeDeleteDialog();
}

async function deleteProduct(name) {
    const url = `/products/${encodeURIComponent(name)}`;
    const error = await sendRequest(url, { method: "DELETE" });
    if (error === "") {
        loadProducts();
        showNotice(name);
    } else {
        showPageError(error);
    }
}

function showNotice(name) {
    deletedProduct = name;
    noticeText.textContent = `"${name}" deleted`;
    notice.hidden = false;
}

function hideNotice() {
    notice.hidden = true;
}

async function restoreProduct(name) {
    const url = `/products/${encodeURIComponent(name)}/restore`;
    const error = await sendRequest(url, { method: "POST" });
    if (error === "") {
        loadProducts();
        hideNotice();
    } else {
        noticeText.textContent = error;    // the Undo button stays, to try again
    }
}

// ----- 8. Edit product values -----

function createEditButton(product) {
    const button = document.createElement("button");
    button.textContent = "Edit";
    button.ariaLabel = `Edit ${product.name}`;
    button.classList.add("edit-button");
    button.addEventListener("click", () => openEditDialog(product));
    return button;
}

function openEditDialog(product) {
    productToEdit = product.name;
    editError.hidden = true; 
    editProductForm.elements["name"].value = product.name;
    editProductForm.elements["category"].value = product.category;
    editProductForm.elements["price"].value = Number(product.price);
    editDialog.showModal();
}


function closeEditDialog() {
    editDialog.close();
}

async function editProduct(event) {
    event.preventDefault();
    const data = new FormData(editProductForm);
    const changes = {
        name: data.get("name"),
        category: data.get("category"),
        price: Number(data.get("price"))
    };
    const url = `/products/${encodeURIComponent(productToEdit)}`;
    const error = await sendRequest(url, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(changes),
    });
    if (error === "") {
        loadProducts();
        closeEditDialog();
    } else {
        editError.textContent = error;
        editError.hidden = false;
    }
}

// ----- 9. Start: what runs when the page opens -----

searchInput.addEventListener("input", searchProducts);

document.querySelector(".product-add").addEventListener("click", openAddProduct);
document.querySelector(".cancel-button").addEventListener("click", closeAddProduct);
addProductForm.addEventListener("submit", addProduct);

document.querySelector(".cancel-delete").addEventListener("click", closeDeleteDialog);
document.querySelector(".confirm-delete").addEventListener("click", confirmDelete);

document.querySelector(".undo-button").addEventListener("click", () => restoreProduct(deletedProduct));
document.querySelector(".close-notice").addEventListener("click", hideNotice);

document.querySelector(".cancel-edit").addEventListener("click", closeEditDialog);
editProductForm.addEventListener("submit", editProduct);

loadProducts();