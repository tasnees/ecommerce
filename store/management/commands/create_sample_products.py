from django.core.management.base import BaseCommand
from store.models import Category, Product
from decimal import Decimal


class Command(BaseCommand):
    help = 'Create sample products for the ceramic e-commerce store'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating sample categories and products...')

        # Create Categories
        categories_data = [
            {'name': 'Vases', 'description': 'Beautiful handcrafted vases for your home'},
            {'name': 'Mugs & Cups', 'description': 'Artisan mugs and cups for your daily brew'},
            {'name': 'Plates', 'description': 'Elegant ceramic plates for dining'},
            {'name': 'Bowls', 'description': 'Handmade bowls for serving and decoration'},
            {'name': 'Tableware', 'description': 'Complete tableware sets'},
            {'name': 'Decorative', 'description': 'Decorative ceramic pieces'},
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created category: {category.name}'))

        # Create Products
        products_data = [
            {
                'name': 'Speckled Bud Vase',
                'category': 'Vases',
                'price': Decimal('45.00'),
                'stock': 12,
                'description': 'A beautiful handcrafted bud vase with speckled glaze finish. Perfect for single stems or small bouquets.',
                'short_description': 'Handcrafted bud vase with speckled glaze',
                'material': 'Stoneware',
                'glaze_type': 'Speckled Matte',
                'dimensions': '15cm x 8cm',
                'weight': Decimal('0.4'),
                'is_featured': True,
            },
            {
                'name': 'Morning Mug',
                'category': 'Mugs & Cups',
                'price': Decimal('28.00'),
                'stock': 25,
                'description': 'Start your day right with this comfortable ceramic mug. Ergonomic handle and perfect size for your morning coffee.',
                'short_description': 'Perfect morning coffee mug',
                'material': 'Earthenware',
                'glaze_type': 'Glossy',
                'dimensions': '10cm x 8cm',
                'weight': Decimal('0.3'),
                'is_featured': True,
            },
            {
                'name': 'Glazed Serving Bowl',
                'category': 'Bowls',
                'price': Decimal('65.00'),
                'compare_at_price': Decimal('85.00'),
                'stock': 8,
                'description': 'Large serving bowl with beautiful reactive glaze. Each piece is unique with its own color variations.',
                'short_description': 'Large serving bowl with reactive glaze',
                'material': 'Stoneware',
                'glaze_type': 'Reactive Glaze',
                'dimensions': '25cm x 12cm',
                'weight': Decimal('1.2'),
            },
            {
                'name': 'Terracotta Planter',
                'category': 'Decorative',
                'price': Decimal('34.00'),
                'stock': 15,
                'description': 'Classic terracotta planter with drainage hole. Perfect for succulents and small plants.',
                'short_description': 'Classic terracotta planter',
                'material': 'Terracotta',
                'glaze_type': 'Unglazed',
                'dimensions': '12cm x 12cm',
                'weight': Decimal('0.6'),
            },
            {
                'name': 'Curved Pitcher',
                'category': 'Tableware',
                'price': Decimal('52.00'),
                'stock': 10,
                'description': 'Elegant curved pitcher with comfortable handle. Great for water, juice, or as a decorative piece.',
                'short_description': 'Elegant curved ceramic pitcher',
                'material': 'Porcelain',
                'glaze_type': 'Glossy White',
                'dimensions': '20cm x 15cm',
                'weight': Decimal('0.8'),
                'is_featured': True,
            },
            {
                'name': 'Stoneware Dinner Set',
                'category': 'Tableware',
                'price': Decimal('189.00'),
                'compare_at_price': Decimal('220.00'),
                'stock': 5,
                'description': 'Complete 16-piece dinner set including plates, bowls, and mugs. Perfect for 4 people.',
                'short_description': '16-piece stoneware dinner set',
                'material': 'Stoneware',
                'glaze_type': 'Matte',
                'dimensions': 'Various',
                'weight': Decimal('8.5'),
                'is_limited_edition': True,
            },
            {
                'name': 'Espresso Cup Set',
                'category': 'Mugs & Cups',
                'price': Decimal('56.00'),
                'stock': 18,
                'description': 'Set of 4 espresso cups with matching saucers. Perfect for your daily espresso ritual.',
                'short_description': 'Set of 4 espresso cups with saucers',
                'material': 'Porcelain',
                'glaze_type': 'Glossy Black',
                'dimensions': '6cm x 5cm each',
                'weight': Decimal('0.5'),
            },
            {
                'name': 'Rustic Salad Plate',
                'category': 'Plates',
                'price': Decimal('32.00'),
                'stock': 22,
                'description': 'Handmade salad plate with rustic charm. Each piece has unique variations.',
                'short_description': 'Handmade rustic salad plate',
                'material': 'Stoneware',
                'glaze_type': 'Speckled',
                'dimensions': '22cm diameter',
                'weight': Decimal('0.5'),
            },
            {
                'name': 'Minimalist Vase Trio',
                'category': 'Vases',
                'price': Decimal('78.00'),
                'stock': 7,
                'description': 'Set of 3 minimalist vases in varying heights. Perfect for modern interiors.',
                'short_description': 'Set of 3 minimalist vases',
                'material': 'Porcelain',
                'glaze_type': 'Matte White',
                'dimensions': '15cm, 20cm, 25cm',
                'weight': Decimal('1.0'),
                'is_featured': True,
            },
            {
                'name': 'Artisan Soup Bowl',
                'category': 'Bowls',
                'price': Decimal('38.00'),
                'stock': 14,
                'description': 'Deep soup bowl with comfortable handles. Perfect for soups, stews, and pasta.',
                'short_description': 'Deep soup bowl with handles',
                'material': 'Stoneware',
                'glaze_type': 'Glossy',
                'dimensions': '18cm x 8cm',
                'weight': Decimal('0.6'),
            },
            {
                'name': 'Tea Cup & Saucer',
                'category': 'Mugs & Cups',
                'price': Decimal('42.00'),
                'stock': 16,
                'description': 'Elegant tea cup with matching saucer. Perfect for afternoon tea.',
                'short_description': 'Elegant tea cup with saucer',
                'material': 'Porcelain',
                'glaze_type': 'Glossy Cream',
                'dimensions': '8cm x 6cm',
                'weight': Decimal('0.3'),
            },
            {
                'name': 'Large Serving Platter',
                'category': 'Plates',
                'price': Decimal('95.00'),
                'stock': 6,
                'description': 'Oversized serving platter for entertaining. Beautiful reactive glaze finish.',
                'short_description': 'Large serving platter',
                'material': 'Stoneware',
                'glaze_type': 'Reactive Glaze',
                'dimensions': '35cm x 25cm',
                'weight': Decimal('2.0'),
            },
        ]

        created_count = 0
        for product_data in products_data:
            category_name = product_data.pop('category')
            product_data['category'] = categories[category_name]
            
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults=product_data
            )
            
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Created product: {product.name} (${product.price})'))
            else:
                self.stdout.write(self.style.WARNING(f'- Product already exists: {product.name}'))

        self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully created {created_count} products!'))
        self.stdout.write(self.style.SUCCESS(f'📦 Total products in database: {Product.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'📁 Total categories: {Category.objects.count()}'))
