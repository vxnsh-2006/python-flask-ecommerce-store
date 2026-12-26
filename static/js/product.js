const priceText = document.getElementById("productPrice");
const basePrice = Number(priceText.dataset.base);

// Display only. The server calculates the real price again.
function updatePrice() {
    let price = basePrice;
    document.querySelectorAll(".variant-btn.active").forEach(btn => {
        if (btn.dataset.price) {
            price += Number(btn.dataset.price) - basePrice;
        }
    });
    priceText.innerText = "₹" + price.toLocaleString("en-IN");
}

document.querySelectorAll(".variant-btn").forEach(button => {
    button.addEventListener("click", () => {
        button.parentElement.querySelectorAll(".variant-btn")
            .forEach(btn => btn.classList.remove("active"));
        button.classList.add("active");

        document.querySelector(`input[name="${button.dataset.variant}"]`).value =
            button.dataset.name;

        if (button.dataset.image) {
            document.getElementById("productImage").src =
                "/static/" + button.dataset.image;
        }
        updatePrice();
    });
});

updatePrice();
