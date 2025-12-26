from django.core.management.base import BaseCommand
from store.models import Product


class Command(BaseCommand):
    help = 'Check product images status'

    def handle(self, *args, **kwargs):
        self.stdout.write('Checking product images...\n')

        products = Product.objects.all()
        
        self.stdout.write(f'Total products: {products.count()}\n')
        
        for product in products:
            has_image = bool(product.main_image)
            image_path = product.main_image.name if product.main_image else 'No image'
            
            status = '✓' if has_image else '✗'
            self.stdout.write(f'{status} {product.name}: {image_path}')
        
        with_images = products.exclude(main_image='').count()
        without_images = products.filter(main_image='').count()
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Products with images: {with_images}'))
        self.stdout.write(self.style.WARNING(f'⚠️  Products without images: {without_images}'))
