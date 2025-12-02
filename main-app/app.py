from flask import Flask, jsonify, render_template, request
import requests
import os
from functools import lru_cache

app = Flask(__name__)

product_service_host = "localhost" if os.getenv("HOSTNAME") is None else "product-service"
cart_service_host = "localhost" if os.getenv("HOSTNAME") is None else "cart-service"
review_service_host = "localhost" if os.getenv("HOSTNAME") is None else "review-service"

@lru_cache(maxsize=128)
def get_products(product_id):
    try:
        response = requests.get(f"http://{product_service_host}:3000/products/{product_id}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching product data: {e}")
        return {"error": "failed to fetch product data"}
    
def get_carts(product_id):
    try:
        response = requests.get(f"http://{cart_service_host}:3002/cart") 
        response.raise_for_status()
        data = response.json()
        total_quantity = 0

        if data.get("success") and isinstance(data.get("data"), list):
            for cart_item in data["data"]:
                try:
                    cart_product_id = int(cart_item.get('product_id'))
                except (ValueError, TypeError):
                    continue

                if cart_product_id == product_id:
                    total_quantity += cart_item.get('quantity', 0)
        
        print(f"total quantity for product_id {product_id}: {total_quantity}")
        return total_quantity

    except requests.exceptions.RequestException as e:
        print(f"Error fetching cart data: {e}")
        return 0 
        
def get_reviews(product_id):
    try:
        response = requests.get(f"http://{review_service_host}:3003/products/{product_id}/reviews")
        response.raise_for_status()
        data = response.json()
    
        return data.get('data', {
            "reviews": [],
            "product": {}
        })
    except requests.exceptions.RequestException as e:
        print(f"Error fetching review data: {e}")
        return {"error": "failed to fetch review data"} 

@app.route('/product/<int:product_id>')
def get_product_info(product_id):
    product = get_products(product_id)
    cart = get_carts(product_id)
    review = get_reviews(product_id)
    
    combined_response = {
        "product": product if "error" not in product else None,
        "cart": cart,
        "review": review.get("reviews", []) if "error" not in review else []
    }
    
    if request.args.get('format') == 'json':
        return jsonify({
            "data": combined_response,
            "message": "Product info fetched successfully"
        }) 

    return render_template('product.html', data=combined_response)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3005, debug=True)