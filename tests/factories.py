# pylint: disable=too-few-public-methods
"""
Test Factory to make fake objects for testing
"""
import factory
from factory.fuzzy import FuzzyChoice, FuzzyDecimal
from service.models import Product, Category


class ProductFactory(factory.Factory):
    """Creates fake products for testing"""

    class Meta:
        """Maps factory to data model"""

        model = Product

    id = factory.Sequence(lambda n: n)
    name = factory.Sequence(lambda n: f"Product {n}")
    description = factory.Faker("text")
    price = FuzzyDecimal(0.5, 2000.0, 2)
    available = factory.Faker("boolean")
    category = FuzzyChoice(
        choices=[
            Category.CLOTHS,
            Category.FOOD,
            Category.HOUSEWARES,
            Category.AUTOMOTIVE,
            Category.TOOLS,
        ]
    )
