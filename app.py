import os
import re
from orders import init_db, save_order, get_order, get_user_orders
from auth import auth
from flask import Flask, render_template, redirect, url_for, session, request
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.register_blueprint(auth)

products = [
{
    "id": 1,
    "name": "iPhone 16",

    "default_price": 79999,
"price": 79999,

    "image": "images/iphone_black.jpg",

    "rating": 4.8,
    "reviews": 1256,

    "description":"Latest Apple iPhone with Apple Intelligence.",

    "variants":{

        "Storage":{

            "128 GB":{
                "price":69999
            },

            "256 GB":{
                "price":79999
            },

            "512 GB":{
                "price":99999
            }

        },

        "Color":{

            "Black":{
                "image":"images/iphone_black.jpg"
            },

            "Blue":{
                "image":"images/iphone_blue.jpg"
            },

            "White":{
                "image":"images/iphone_white.jpg"
            }

        }

    },

    "specifications":{

        "Brand":"Apple",
        "Display":"6.1-inch OLED",
        "Processor":"Apple A18",
        "Battery":"3561 mAh",
        "Camera":"48MP"

    }

},

    {
    "id": 2,
    "name": "Gaming Laptop",
    "price": 69999,
    "image": "images/gaming_laptop.jpg",
    "rating": 4.6,
    "reviews": 1896,
    "description": "Powerful gaming laptop with dedicated graphics for gaming, editing and programming.",

    "variants":{

    "RAM":{

        "8 GB":{

            "price":69999

        },

        "16 GB":{

            "price":74999

        },

        "32 GB":{

            "price":84999

        }

    },

    "Storage":{

        "512 GB SSD":{

            "price":69999

        },

        "1 TB SSD":{

            "price":79999

        }

    }

},

    "specifications": {
        "Brand": "ASUS",
        "Processor": "Intel Core i7-13700H",
        "RAM": "16 GB DDR5",
        "Storage": "512 GB SSD",
        "Graphics": "RTX 4060 8GB",
        "Display": "15.6-inch FHD 144Hz",
        "Battery": "90 Wh",
        "Operating System": "Windows 11",
        "Warranty": "1 Year ASUS Warranty"
    }
},
    {
    "id": 3,
    "name": "AirPods MAX",
    "price": 67900,
    "image": "images/headphone_white.jpg",
    "rating": 4.5,
    "reviews": 2876,
    "description": "Premium wireless headphones with immersive sound and long battery life.",

    "variants": {
    "Color":{

    "Black":{

        "image":"images/headphone_black.jpg"

    },

    "purple":{

        "image":"images/headphone_purple.jpg"

    },

     "orange":{

        "image":"images/headphone_orange.jpg"

    },


    "White":{

        "image":"images/headphone_white.jpg"

    },

    "blue":{

        "image":"images/headphone_blue.jpg"

    }

}
},

    "specifications": {
        "Brand": "Marshall",
        "Driver Size": "40 mm",
        "Connectivity": "Bluetooth 5.3",
        "Battery Backup": "80 Hours",
        "Charging Port": "USB Type-C",
        "Noise Cancellation": "Yes",
        "Color": "Black",
        "Warranty": "1 Year"
    }
},

    {
    "id": 4,
    "name": "Sneakers",
    "price": 9999,
    "image": "images/sneakers.jpg",
    "rating": 4.2,
    "reviews": 1156,
    "description": "Premium Nike sneakers designed for comfort and style.",

   "variants": {
    "Size": [
        "UK 6",
        "UK 7",
        "UK 8",
        "UK 9",
        "UK 10"
    ],

 "Color":{

    "Black":{

        "image":"images/sneakers_black.jpg"

    },

    "White":{

        "image":"images/sneakers_white.jpg"

    },

    "RED":{

        "image":"images/sneakers_red.jpg"

    }

}
},

"specifications": {
    "Brand": "Nike",
    "Color": "Black",
    "Material": "Leather",
    "Sole": "Rubber"
}
    },
    {
    "id": 5,
    "name": "Watch",
    "price": 5999,
    "image": "images/watch.jpg",
    "rating": 4.4,
    "reviews": 896,
    "description": "Elegant analog watch with premium leather strap.",

    "variants": {
    "Strap": [
        "Leather",
        "Steel",
        "Silicone"
    ]
},

    "specifications": 
    {
        "Brand": "Rolex",
        "Display": "Analog",
        "Dial Color": "Black",
        "Strap Material": "Leather",
        "Water Resistant": "50 m",
        "Glass": "Mineral Glass",
        "Movement": "Quartz",
        "Warranty": "2 Years"
    }
},
    {
    "id": 6,
    "name": "Perfume",
    "price": 5999,
    "image": "images/perfume.jpg",
    "rating": 4.7,
    "reviews": 642,
    "description": "Luxury fragrance with long-lasting freshness.",

    "variants": {
    "Volume": [
        "50 ml",
        "100 ml",
        "200 ml"
    ]
},

    "specifications": {
        "Brand": "Versace",
        "Fragrance": "Fresh Citrus",
        "Volume": "100 ml",
        "Gender": "Men",
        "Type": "Eau De Toilette",
        "Longevity": "8-10 Hours",
        "Country": "Italy",
        "Warranty": "Authenticity Guaranteed"
    }
},
]

def find_product(product_id):
    return next((p for p in products if p["id"] == product_id), None)


def choose_options(product, submitted):
    """Keep only choices that really exist; otherwise use the default."""
    chosen = {}
    for group, options in product.get("variants", {}).items():
        names = list(options)
        default = names[0]
        if isinstance(options, dict):
            for name, data in options.items():
                if (data.get("price") == product["price"]
                        or data.get("image") == product["image"]):
                    default = name
        value = submitted.get(group)
        chosen[group] = value if value in names else default
    return chosen


def price_and_image(product, chosen):
    """Work out price and image from our own data, never from the browser."""
    price = product["price"]
    image = product["image"]
    for group, name in chosen.items():
        options = product["variants"][group]
        if isinstance(options, dict):
            data = options[name]
            price += data.get("price", product["price"]) - product["price"]
            image = data.get("image", image)
    return price, image


@app.route("/")
def home():

    search = request.args.get("search", "").lower()

    if search:

        filtered_products = []

        for product in products:
            if search in product["name"].lower():
                filtered_products.append(product)

    else:
        filtered_products = products

    return render_template(
        "index.html",
        products=filtered_products,
        search=search
    )

@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = find_product(product_id)
    if product is None:
        return "Product Not Found", 404

    options = choose_options(product, request.form)
    cart = session.get("cart", [])

    for item in cart:
        if item["product_id"] == product_id and item["options"] == options:
            item["quantity"] += 1
            break
    else:
        cart.append({"product_id": product_id, "options": options, "quantity": 1})

    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/increase/<int:index>")
def increase(index):

    cart = session.get("cart", [])

    if 0 <= index < len(cart):
        cart[index]["quantity"] += 1

    session["cart"] = cart

    return redirect(url_for("cart"))

@app.route("/decrease/<int:index>")
def decrease(index):

    cart = session.get("cart", [])

    if 0 <= index < len(cart):

        if cart[index]["quantity"] > 1:
            cart[index]["quantity"] -= 1
        else:
            cart.pop(index)

    session["cart"] = cart

    return redirect(url_for("cart"))

@app.route("/remove/<int:index>")
def remove(index):

    cart = session.get("cart", [])

    if 0 <= index < len(cart):
        cart.pop(index)

    session["cart"] = cart

    return redirect(url_for("cart"))

@app.route("/clear")
def clear():
    session.clear()
    return "Cart Cleared!"

def build_cart():
    cart_products = []
    total = 0

    for index, item in enumerate(session.get("cart", [])):
        product = find_product(item["product_id"])
        if product is None:
            continue

        price, image = price_and_image(product, item["options"])
        subtotal = price * item["quantity"]
        total += subtotal

        cart_products.append({
            "cart_index": index,
            "name": product["name"],
            "image": image,
            "price": price,
            "options": item["options"],
            "quantity": item["quantity"],
            "subtotal": subtotal,
        })

    return cart_products, total


@app.route("/cart")
def cart():
    cart_products, total = build_cart()
    return render_template("cart.html", cart_products=cart_products, total=total)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    items, total = build_cart()
    if not items:
        return redirect(url_for("cart"))

    details = {k: request.form.get(k, "").strip()
               for k in ("name", "phone", "address", "pincode")}
    error = None

    if request.method == "POST":
        if not details["name"] or not details["address"]:
            error = "Name and address are required."
        elif not re.fullmatch(r"[6-9][0-9]{9}", details["phone"]):
            error = "Enter a valid 10-digit mobile number."
        elif not re.fullmatch(r"[1-9][0-9]{5}", details["pincode"]):
            error = "Enter a valid 6-digit PIN code."
        else:
            session["last_order"] = save_order(details, items, total, session["user_id"])
            session.pop("cart", None)
            return redirect(url_for("order_success"))

    return render_template("checkout.html", items=items, total=total,
                           details=details, error=error)


@app.route("/order-success")
def order_success():
    order = get_order(session.get("last_order"))
    if order is None:
        return redirect(url_for("home"))
    return render_template("success.html", order=order)




@app.route("/my-orders")
def my_orders():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    orders = get_user_orders(session["user_id"])
    return render_template("my_orders.html", orders=orders, needs_order=False)

@app.route("/product/<int:product_id>")
def product(product_id):

    selected_product = None

    for item in products:
        if item["id"] == product_id:
            selected_product = item
            break

    if selected_product is None:
        return "Product Not Found"

    return render_template(
        "product.html",
        product=selected_product,
        selected=choose_options(selected_product, {})
    )

init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")