from django.contrib.postgres.fields import ArrayField
from django.db import models


class Product(models.Model):
    unique_id = models.CharField(max_length=200, unique=True)

    product_title = models.CharField(max_length=500, null=True, blank=True)
    product_code = models.CharField(max_length=100, null=True, blank=True)
    product_manufacturer = models.CharField(max_length=200, null=True, blank=True)
    product_color = models.CharField(max_length=100, null=True, blank=True)
    product_memory = models.CharField(max_length=100, null=True, blank=True)
    product_regular_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    product_sale_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    product_screen_diagonal = models.CharField(max_length=100, null=True, blank=True)
    product_screen_resolution = models.CharField(max_length=100, null=True, blank=True)
    product_review_count = models.IntegerField(null=True, blank=True)

    product_images = ArrayField(
        models.CharField(max_length=500),
        null=True,
        blank=True,
    )

    product_specs = models.JSONField(null=True, blank=True, default=dict)

    json_full = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"Product: {self.product_title} ({self.product_code})"

    class Meta:
        verbose_name = "Product"
