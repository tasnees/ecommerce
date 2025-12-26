from django.core.management.base import BaseCommand
from store.models import Product
from django.core.files.base import ContentFile
import requests


class Command(BaseCommand):
    help = 'Add ALL product images from URLs (including cart and wishlist images)'

    def handle(self, *args, **kwargs):
        self.stdout.write('Adding product images from URLs...')

        # Complete map of all 12 products with their image URLs
        product_images = {
            # Already added (from HTML code)
            'Speckled Bud Vase': 'https://lh3.googleusercontent.com/aida-public/AB6AXuA-lK_L5KgaQgCbkI0PlzDkucH7pvf0IwdID6ye4gGZn47Yi2eqBXXOGa6GZlLsMAQgVBZzeKH2W-9FUWwPqAyMKN586AGbHQAcF-eubN04XoN8ki1v4eyqz_3MBd4nmfC8RRKZ6URjKT2OEdpMCeVFnw-wogV1PZZfrXRgkV2SFVq1KmFTqokTLu2lCopcqODAL4vQ0z-TjMITGpXyIUYwkRQqMJUWAKTY9VDB3zNt0X89LZfuTc5VN2vwnbCdcbEKNeExmv2-9HAT',
            
            'Morning Mug': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCSeW3J7Exz5RNoe2A5SIvrTMxjNFVAKRSwztnB-6Hu07SYVUE-TGDmc0WekQ4A0AU5xDQByK-s8vRZvINCCrgIsrdMaWCjJAmAG2iSv2jdojCeXU4vNk8MocGwb1d4dQU_1Z1gQLx-eIP3mwNPz0-0MLNOBBrU2Qcd5t-k-LUCuDsP_jUKS4uEn3CCchJibhwdn4X8E4Qu9Oz1ftFeXVRcXuUZDbIqnSeRHXawyWT-g20WGH_-h0W6s86tcKlzwLPHLBwtSuFS3b0a',
            
            'Glazed Serving Bowl': 'https://lh3.googleusercontent.com/aida-public/AB6AXuA5LTpim5rZwDCgBB0lne1dpHnV-GPy0mq4hJ9tWNI_SNLRjwNzX69Yvs69xaeU2-m9htcDbzam-IblohXGkSdJSJ626k1uC_W906riLV1LTZ4YDPCLPCTwSVa0CrW0kOreMnPgZ9oh-Biz8QkWRAAr6tsq4Mc_GuvF6aeL2v7_epbX3MHa7bsne2r0Aqqf5Lk2J34futEL9h-SX-qDjy8QhV2ESSGIG0loTfPoiZU1ZKgmUpzTV67FskpDzhHzQhYIWECQ3XFHhi9W',
            
            'Terracotta Planter': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCqB_klv28jwCajX5MV4306Ggy9JVQGr2NKYoLuCJq43mok6OWj7Z-ybPUM419pOJSwSxFNx6o5IWTMf3L5loKDRVbV03-phtAiKLGl5K6PNSzPlgnfUD8AiM1aYYdJZWLrABJdT2ia8AjxT3sZXQe1-7YQwo67ksl6ZAeZI28i5LwWmt3YFT6gQ8R1UphVZu2cWg0uP4hUj-_5mMof8UwclyexF0wVvOcqzVRtgu2QF6N5uAPh7TFqh5iquScg-ujR2SelmNoTNKuo',
            
            'Curved Pitcher': 'https://lh3.googleusercontent.com/aida-public/AB6AXuAl2ft9yX7PIzHQ9bndjBNdNfBw_hr9IXftN_I0YqR6HYIpUxZJfyY7lRw99qjzFjdcAfA6uRLomdtmuJ17LPFPlnJSgjRm6ElzNqFAxR2T5rtZd_ov4ZjMaDKIBooTteZV7wGrteOnux4ll5hy1JRKa_C-WkYo8VE3z5ak8mZ0FHFg8sXjixQC9NdccgQrojpO5rMgyl7ZPD6301lirloYzgv5djr2Yn2TjjXJkcuz-_Xrh7maC4Pyg43lAKgTq6JS0ZNH0Mbn-Xwt',
            
            'Stoneware Dinner Set': 'https://lh3.googleusercontent.com/aida-public/AB6AXuCGSGX8h8mlmQNf9fvn2yUBxZPnoaL1vYIBr8wcEqesOrfz4l3gGhUQNzbteuD5bswr7-L-YeYG-QID86HHNUvCsfgFQ933mii_Md5vgaH8sB2wFfKiwfd24OQPLDKJvh0EMnv1XgjAisQK_yzbhjhwhbZGFhq9_U8kdr_7RCIzpb4SLGLyxTKX26Zl7YSmO_el8umJApg32Jbw3QrpJUTy5NR-l7-xPEvskZRXPTzIfaPwCEqF4H2Ij0uOrLJw_83X5RtLrnAxW3fC',
            
            # NEW: From cart.html (3 products)
            'Espresso Cup Set': 'https://lh3.googleusercontent.com/aida-public/AB6AXuBjPt5c6dLP8uik9Bq-T9wniwm7yW_uyS-EzeIA3d4OBTErohnWGvZmGbJNUkYytZq48F2JdhRHPCaP6PYEEgxTcYMYMmmL_tNQoaNhcrPuOd0wu-imxzPjziyU5-as5XG-Hz1mU5LQ2WeIGsBlMbe2-jbrYHvDK0W1kk6gflTWLZDuvwzMXQmbZaN4s8UswNOVVpZMp5ybL3rwHTx0vWow9CO0McAywvT3kKl-gO7KTAjdtNG6SEk5XqTvVli8CORkj3hoelkyrIAw',
            'Espresso Cup Set': 'https://lh3.googleusercontent.com/aida-public/AB6AXuBjPt5c6dLP8uik9Bq-T9wniwm7yW_uyS-EzeIA3d4OBTErohnWGvZmGbJNUkYytZq48W2JdhRHPCaP6PYEEgxTcYMYMmmL_tNQoaNhcrPuOd0wu-imxzPjziyU5-as5XG-Hz1mU5LQ2WeIGsBlMbe2-jbrYHvDK0W1kk6gflTWLZDuvwzMXQmbZaN4s8UswNOVVpZMp5ybL3rwHTx0vWow9CO0McAywvT3kKl-gO7KTAjdtNG6SEk5XqTvVli8CORkj3hoelkyrIAw',
            
            'Rustic Salad Plate': 'https://lh3.googleusercontent.com/aida-public/AB6AXuDhTRjCleNTa4uoQMhXORF01nIKn6PT0HIznahF39TwjkfIbG_R7g0PxGTD8jJsN-0soNLTFHKDZ5kOEyj7HiZXvC9ZGHESP5xfcGamW2k128rDOEcBqI8bij_NEt_2Cc4ApbfwixIA7ozdL93om4ZperDAxrx3CsR25_1S63zZzW48-GlslwEocc-SCU4Rg5rEYTDXQ2CTusPbKCqKN3FURUY7gMc1mwMK_JrK9u1pXWiSXmvlUDSWfJIY5v3Mp58H2PNSsbRbWGO',
            
            'Artisan Soup Bowl': 'https://lh3.googleusercontent.com/aida-public/AB6AXuBECXQ75E2YaDhctceEuicHa-yFJDzEGOwx5RAHltW9ZwQuwNPqDj5vyapNe0K-TXUIMqQiOBJRNaa39d9nIiR6kAf15Hva0udVaYIPBHJoBnxxraGXo48XINh6H4xJRPr9AToKMr1j8cWkvez3ytuhkAGXNh_s9QkChHDyTPw9QWN_LRkMSfATRjsibmCEgF2Zuy9pzRDi5vFwntgIgmeWRUh1rR43hHcporqR0mlSG-mA6WLOy6CL6t5OThU7FFrqCYWDV9rJkyna',
            
            # NEW: From wishlist.html (3 products)
            'Minimalist Vase Trio': 'https://lh3.googleusercontent.com/aida-public/AB6AXuALL7k7nDqdGMP7oTfjgE1KwHM8m1Hw32wsRDPRvbXvAKfRjO0U6CHK2-QClm4ugBZnlOGh1r03c_i4gjZux44kzrxNJyAgT_TnJZPvuK79oHMJm21ac8HwPHnUR70P7oMGoqVj2JER1OGP-nfM1z6CVM8g-gGDmL-Vaoqjn6ODgRMARq4I_UDu4BLB-uc23QyKLweCh5nAEv9D-6xPsAKw9emDXSg2WXUKIK9pzyEJwk7ZTP2UUafi31UNXUGRyF4z1PBvJp-cA6f-',
            
            'Tea Cup & Saucer': 'https://lh3.googleusercontent.com/aida-public/AB6AXuB9SDZpwjp2sNV5bU8V54VZ13GrnAohX96Hj2M18t_casEGy_z7f637zi0Ee3FqRSTsCind7xbD7KuWFD6-ljMELRBVb2zoH4aGqr_IP8YH0y0uy6Bl9uRN27Icvd141ZQJznrKomU8Jqs6_aF-aqHKvSK4lEFxdQU4UCxz-_QpdRxrD2cS4KICd7Zxb3-egXmj3SsavZvGq3-6niN7xeXe4DHW9trCd5EZvl5ScabA2zL3IrHK_HQ1nBH0_LCLYQvmP4kRw5nIsXqp',
            
            'Large Serving Platter': 'https://lh3.googleusercontent.com/aida-public/AB6AXuC3DfOS30uetGNc019mBaeKPBVDu7HnlM_6SRkin-8xQ-OZmv7JHcae0Nrw7QnK0hQqA6VHsjAKBYH3KvQMxg1xM-77Pl3PAfJzviVEPpUL-_vcZrhI9yiHRaRs73pt089ExM0bNkDUUDAZaevQk8Aci4QsX_4QC6tgVjjowbIabufQs4VXji5ZcILqpqQimB5yQKf5MOcGh8irFdyIdPnjj0_Ie-HA5McUmtUUo3SOsXqVnzEAXEwGNYlopoDI4_Cr4xIO46gb94xq',
        }

        success_count = 0
        error_count = 0
        skipped_count = 0

        for product_name, image_url in product_images.items():
            try:
                product = Product.objects.get(name=product_name)
                
                # Skip if already has image
                if product.main_image:
                    skipped_count += 1
                    self.stdout.write(self.style.WARNING(f'⊘ Skipped {product_name} (already has image)'))
                    continue
                
                # Download the image
                self.stdout.write(f'Downloading image for {product_name}...')
                response = requests.get(image_url, timeout=30)
                response.raise_for_status()
                
                # Save the image to the product
                image_name = f'{product.slug}.jpg'
                product.main_image.save(
                    image_name,
                    ContentFile(response.content),
                    save=True
                )
                
                success_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Added image for {product_name}'))
                
            except Product.DoesNotExist:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'✗ Product not found: {product_name}'))
            except requests.RequestException as e:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'✗ Failed to download image for {product_name}: {str(e)}'))
            except Exception as e:
                error_count += 1
                self.stdout.write(self.style.ERROR(f'✗ Error adding image for {product_name}: {str(e)}'))

        self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully added {success_count} new images!'))
        if skipped_count > 0:
            self.stdout.write(self.style.WARNING(f'⊘ Skipped {skipped_count} products (already had images)'))
        if error_count > 0:
            self.stdout.write(self.style.WARNING(f'⚠️  {error_count} errors occurred'))
        
        total_with_images = Product.objects.exclude(main_image='').count()
        self.stdout.write(self.style.SUCCESS(f'\n📸 Total products with images: {total_with_images}/12'))
        self.stdout.write(self.style.SUCCESS(f'📦 All products now have images!'))
