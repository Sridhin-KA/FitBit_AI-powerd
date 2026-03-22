from django.db import models

class user(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    password = models.CharField(max_length=100)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True, default='profile_pics/default-avatar.png')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

from django.db import models

class Seller(models.Model):
    # Status choices
    STATUS_CHOICES = (
        ('pending', 'Pending Verification'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('suspended', 'Suspended'),
    )

    company_name = models.CharField(max_length=150)
    owner_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)  # Make email unique
    phone = models.CharField(max_length=15)
    address = models.TextField()
    gst_number = models.CharField(max_length=15, unique=True)
    password = models.CharField(max_length=100)
    
    # New fields for verification
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    registered_date = models.DateTimeField(auto_now_add=True)
    verified_date = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(null=True, blank=True)
    verified_by = models.ForeignKey('user', on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_sellers')
    
    # Documents for verification (optional)
    gst_certificate = models.FileField(upload_to='seller_documents/gst/', null=True, blank=True)
    business_license = models.FileField(upload_to='seller_documents/license/', null=True, blank=True)
    address_proof = models.FileField(upload_to='seller_documents/address/', null=True, blank=True)

    def __str__(self):
        return f"{self.company_name} - {self.get_status_display()}"

    class Meta:
        ordering = ['-registered_date']

class meals(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    meal_type = models.CharField(max_length=10)

class products(models.Model):
    seller = models.ForeignKey(Seller,on_delete=models.CASCADE)
    product_name = models.CharField(max_length=150)
    description = models.TextField()
    image = models.ImageField(upload_to='product_images/',null=True,blank=True)
    category = models.CharField(max_length=200)
    calories = models.PositiveIntegerField(null=True)
    protein = models.FloatField(null=True, blank=True)
    carbs = models.FloatField(null=True, blank=True)
    fat = models.FloatField(null=True, blank=True)
    fiber= models.FloatField(null=True, blank=True)
    price = models.DecimalField(max_digits=8,decimal_places=2)
    stock_quantity = models.PositiveIntegerField()
    weight = models.FloatField(null=True, blank=True)
    
    def __str__(self):
        return self.product_name
    



class Orders(models.Model):

    ORDER_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('prepared', 'Prepared'),
        ('dispatched', 'Dispatched'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )

    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )

    PLAN_CHOICES = (
        ('single', 'Single Day'),
        ('weekly', 'Weekly Plan'),
        ('monthly', 'Monthly Plan'),
    )

    # 🔗 Relations
    customer = models.ForeignKey(user, on_delete=models.CASCADE, related_name='orders')
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, null=True, blank=True)

    # 📦 Order Info
    order_id = models.CharField(max_length=100, unique=True)
    order_date = models.DateTimeField(auto_now_add=True)

    # 🏠 Delivery Address
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    pincode = models.CharField(max_length=10)

    # 🗓️ Subscription / Plan
    plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default='single'
    )
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField(null=True, blank=True)

    # 💰 Payment
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    razorpay_order_id = models.CharField(max_length=200, null=True, blank=True) 
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending'
    )

    # 🚚 Order Status
    order_status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default='pending'
    )

    def __str__(self):
        return f"Order {self.order_id} - {self.customer.name}"
    
class OrderItem(models.Model):
    order = models.ForeignKey(Orders, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(products, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product.product_name} ({self.quantity})"
class Feedbacks(models.Model):
    user = models.ForeignKey(user, on_delete=models.CASCADE)
    product = models.ForeignKey(products, on_delete=models.CASCADE, null=True, blank=True)
    order = models.ForeignKey(Orders, on_delete=models.CASCADE, null=True, blank=True)
    rating = models.IntegerField(default=5, choices=[(i, i) for i in range(1, 6)])
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.user.name} - {self.rating}★"

    class Meta:
        ordering = ['-submitted_at']

class Cart(models.Model):
    user_email = models.EmailField()
    product = models.ForeignKey(products, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user_email', 'product']  # Prevent duplicate products for same user
    
    def __str__(self):
        return f"{self.user_email} - {self.product.product_name} ({self.quantity})"
    
    @property
    def total_price(self):
        return self.product.price * self.quantity
