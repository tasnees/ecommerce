from django.core.management.base import BaseCommand
from store.models import Product
from django.core.files.base import ContentFile
import requests


class Command(BaseCommand):
    help = 'Fix swapped images for Tea Cup & Saucer and Minimalist Vase Trio'

    def handle(self, *args, **kwargs):
        self.stdout.write('Fixing swapped product images...')

        # Correct image URLs
        correct_images = {
            'Minimalist Vase Trio': 'https://lh3.googleusercontent.com/aida-public/AB6AXuALL7k7nDqdGMP7oTfjgE1KwHM8m1Hw32wsRDPRvbXvAKfRjO0U6CHK2-QClm4ugBZnlOGh1r03c_i4gjZux44kzrxNJyAgT_TnJZPvuK79oHMJm21ac8HwPHnUR70P7oMGoqVj2JER1OGP-nfM1z6CVM8g-gGDmL-Vaoqjn6ODgRMARq4I_UDu4BLB-uc23QyKLweCh5nAEv9D-6xPsAKw9emDXSg2WXUKIK9pzyEJwk7ZTP2UUafi31UNXUGRyF4z1PBvJp-cA6f-',
            'Tea Cup & Saucer': 'https://lh3.googleusercontent.com/aida-public/AB6AXuB9SDZpwjp2sNV5bU8V54VZ13GrnAohX96Hj2M18t_casEGy_z7f637zi0Ee3FqRSTsCind7xbD7KuWFD6-ljMELRBVb2zoH4aGqr_IP8YH0y0uy6Bl9uRN27Icvd141ZQJznrKomU8Jqs6_aF-aqHKvSK4lEFxdQU4UCxz-_QpdRxrD2cS4KICd7Zxb3-egXmj3SsavZvGq3-6niN7xeXe4DHW9trCd5EZvl5ScabA2zL3IrHK_HQ1nBH0_LCLYQvmP4kRw5nIsXqp',
        }

        success_count = 0
        error_count = 0

        for product_name, image_url in correct_images.items():
            try:
                product = Product.objects.get(name=product_name)
                
                # Delete old image
                if product.main_image:
                    product.main_image.delete(save=False)
                
                # Download the correct image
                self.stdout.write(f'Downloading correct image for {product_name}...')
                response = requests.get(image_url, timeout=30)
                response.raise_for_status()
                
                # Save the correct image to the product
                image_name = f'{product.slug}.jpg'
                product.main_image.save(
                    image_name,
                    ContentFile(response.content),
                    save=True
                )
                
                success_count += 1
                self.stdout.write(self.style.SUCCESS(f'[OK] Fixed image for {product_name}'))
                
            except Product.DoesNotExist:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'[ERROR] Product not found: {product_name}'))
            except requests.RequestException as e:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'[ERROR] Failed to download image for {product_name}: {str(e)}'))
            except Exception as e:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'[ERROR] Error fixing image for {product_name}: {str(e)}'))

        self.stdout.write(self.style.SUCCESS(f'\n[SUCCESS] Successfully fixed {success_count} images!'))
        if error_count > 0:
            self.stdout.write(self.style.WARNING(f'[WARNING] {error_count} errors occurred'))
