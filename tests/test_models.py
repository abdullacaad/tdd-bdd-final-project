"""
Test cases for Product Model
"""
import os
import logging
import unittest
from decimal import Decimal
from service.models import Product, Category, db
from service import app
from tests.factories import ProductFactory

DATABASE_URI = os.getenv(
    "DATABASE_URI", "postgresql://postgres:postgres@localhost:5432/postgres"
)


######################################################################
#  P R O D U C T   M O D E L   T E S T   C A S E S
######################################################################
# pylint: disable=too-many-public-methods
class TestProductModel(unittest.TestCase):
    """Test Cases for Product Model"""

    @classmethod
    def setUpClass(cls):
        """This runs once before the entire test suite"""
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        Product.init_db(app)

    @classmethod
    def tearDownClass(cls):
        """This runs once after the entire test suite"""
        db.session.close()

    def setUp(self):
        """This runs before each test"""
        db.session.query(Product).delete()  # clean up the last tests
        db.session.commit()

    def tearDown(self):
        """This runs after each test"""
        db.session.remove()

    ######################################################################
    #  T E S T   C A S E S
    ######################################################################

    def test_create_a_product(self):
        """It should Create a product and assert that it exists"""
        product = Product(name="Fedora", description="A red hat", price=12.50, available=True, category=Category.CLOTHS)
        self.assertEqual(str(product), "<Product Fedora id=[None]>")
        self.assertTrue(product is not None)
        self.assertEqual(product.id, None)
        self.assertEqual(product.name, "Fedora")
        self.assertEqual(product.description, "A red hat")
        self.assertEqual(product.available, True)
        self.assertEqual(product.price, 12.50)
        self.assertEqual(product.category, Category.CLOTHS)

    def test_add_a_product(self):
        """It should Create a product and add it to the database"""
        products = Product.all()
        self.assertEqual(products, [])
        product = ProductFactory()
        product.id = None
        product.create()
        # Assert that it was assigned an id and shows up in the database
        self.assertIsNotNone(product.id)
        products = Product.all()
        self.assertEqual(len(products), 1)
        # Check that it matches the original product
        new_product = products[0]
        self.assertEqual(new_product.name, product.name)
        self.assertEqual(new_product.description, product.description)
        self.assertEqual(Decimal(new_product.price), product.price)
        self.assertEqual(new_product.available, product.available)
        self.assertEqual(new_product.category, product.category)

    def test_read_a_product(self):
        """It should Read a product"""
        product = ProductFactory()
        product.id = None
        product.create()
        found = Product.find(product.id)
        self.assertIsNotNone(found)
        self.assertEqual(found.id, product.id)
        self.assertEqual(found.name, product.name)

    def test_update_a_product(self):
        """It should Update a product"""
        product = ProductFactory()
        product.id = None
        product.create()
        product.name = "Updated Product"
        product.update()
        found = Product.find(product.id)
        self.assertEqual(found.name, "Updated Product")

    def test_delete_a_product(self):
        """It should Delete a product"""
        product = ProductFactory()
        product.id = None
        product.create()
        self.assertEqual(len(Product.all()), 1)
        product.delete()
        self.assertEqual(len(Product.all()), 0)

    def test_list_all_products(self):
        """It should List all products"""
        for _ in range(5):
            product = ProductFactory()
            product.id = None
            product.create()
        self.assertEqual(len(Product.all()), 5)

    def test_find_by_name(self):
        """It should Find products by name"""
        products = []
        for _ in range(5):
            product = ProductFactory()
            product.id = None
            product.create()
            products.append(product)
        found = list(Product.find_by_name(products[0].name))
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].id, products[0].id)

    def test_find_by_category(self):
        """It should Find products by category"""
        for _ in range(3):
            product = ProductFactory(category=Category.FOOD)
            product.id = None
            product.create()
        for _ in range(2):
            product = ProductFactory(category=Category.TOOLS)
            product.id = None
            product.create()
        self.assertEqual(len(list(Product.find_by_category(Category.FOOD))), 3)
        self.assertEqual(len(list(Product.find_by_category(Category.TOOLS))), 2)

    def test_find_by_availability(self):
        """It should Find products by availability"""
        for _ in range(3):
            product = ProductFactory(available=True)
            product.id = None
            product.create()
        for _ in range(2):
            product = ProductFactory(available=False)
            product.id = None
            product.create()
        self.assertEqual(len(list(Product.find_by_availability(True))), 3)
        self.assertEqual(len(list(Product.find_by_availability(False))), 2)

    def test_find_by_price(self):
        """It should Find products by price"""
        products = []
        for _ in range(3):
            product = ProductFactory(price=Decimal("10.50"))
            product.id = None
            product.create()
            products.append(product)
        found = list(Product.find_by_price("10.50"))
        self.assertEqual(len(found), 3)

    def test_update_no_id(self):
        """It should not Update a Product with no id"""
        product = ProductFactory()
        product.id = None
        self.assertRaises(Exception, product.update)

    def test_deserialize_bad_available(self):
        """It should not deserialize a bad available value"""
        product = Product()
        data = {
            "name": "Hat",
            "description": "A red fedora",
            "price": "59.95",
            "available": "yes",
            "category": "CLOTHS",
        }
        self.assertRaises(Exception, product.deserialize, data)

    def test_deserialize_bad_category(self):
        """It should not deserialize a bad category"""
        product = Product()
        data = {
            "name": "Hat",
            "description": "A red fedora",
            "price": "59.95",
            "available": True,
            "category": "INVALID",
        }
        self.assertRaises(Exception, product.deserialize, data)

    def test_deserialize_no_data(self):
        """It should not deserialize no data"""
        product = Product()
        self.assertRaises(Exception, product.deserialize, None)
