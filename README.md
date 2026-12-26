# ShopNest

A Flask e-commerce web app with product variants, a cart, OTP/email login and order history.

## Overview
ShopNest lets users search and browse products, choose variants, manage a cart, log in, place cash-on-delivery orders and view past orders.

## Problem Statement
Build a simple online store where prices can't be tampered with from the browser and each user sees only their own orders.

## Dataset
No external dataset. Six sample products (phone, laptop, headphones, sneakers, watch, perfume) are defined in `app.py`. Users and orders are stored in SQLite (`snapkart.db`).

## Tools and Technologies
Python, Flask, SQLite, Jinja2, HTML, CSS, JavaScript, Bootstrap 5

## Methods
- Server-side price calculation from the selected variants
- Session-based cart
- Login by mobile OTP (demo) or email and password
- Password and OTP hashing, OTP expiry and attempt limit
- Parameterized SQL queries and checkout input validation

## Key Insights
- Browser values shouldn't be trusted, so the server calculates prices.
- A phone number typed at checkout doesn't prove identity, so orders are linked to accounts.

## Dashboard/Model/Output
The output is a web app with home, product, login, cart, checkout and My Orders pages. It has no dashboard or ML model.

## How to Run this project?
```bash
pip install flask
python app.py
```
Open http://127.0.0.1:5000. In this demo, the OTP is printed in the terminal.

## Results & Conclusion
The app covers the shopping flow from browsing to order history. It is a learning project and not yet production-ready.

## Future Work
- Real SMS OTP and password-attempt limits
- CSRF protection for cart and checkout
- Move products to the database and compress images
- Product recommendation system
- Online payments and deployment

## Author and Contact
**Vansh**, B.Tech ECE (AI and Data Analytics), DCRUST Murthal

- Email: tryvansh2006@gmail.com
- GitHub: https://github.com/vxnsh-2006
- LinkedIn: https://www.linkedin.com/in/vansh-saini-a38210329/
