KARNATAKA FOOD DELIVERY ANALYTICS DATASET
Synthetic practice data; no real personal or business data.
Orders: 5,000 rows. Customers: 1,200. Restaurants: 150. Delivery partners: 250.
Karnataka cities: Bengaluru, Mysuru, Mangaluru, Hubballi, Dharwad, Belagavi, Shivamogga, Udupi, Davanagere, Tumakuru and Ballari.
Relationships: Orders.customer_id -> Customers.customer_id; Orders.restaurant_id -> Restaurants.restaurant_id; Orders.delivery_partner_id -> Delivery_Partners.delivery_partner_id.
Orders cover Jan-Dec 2025. Includes cuisine, restaurant type, order type, status, INR amounts, discounts, promo codes, payment methods, delivery time, traffic, weather, ratings and feedback.
Blank actual delivery time/delivered_datetime is expected for orders not delivered. Filter Order_Status = Delivered for delivery-time analysis. total_amount_inr is customer-facing order total, not platform profit.
