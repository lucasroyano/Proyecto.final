from django.core.management.base import BaseCommand
from core.models import Category, Label, Item
from django.utils.text import slugify


class Command(BaseCommand):
    help = 'Pobla la base de datos con productos de Taekwondo'

    def handle(self, *args, **kwargs):
        self.stdout.write('Poblando base de datos con productos de Taekwondo...')

        # Limpiar datos existentes
        Item.objects.all().delete()
        Category.objects.all().delete()
        Label.objects.all().delete()
        
        # Crear etiquetas
        nuevo = Label.objects.create(
            title='Nuevo',
            css_class='success',
            color='#28a745'
        )
        
        oferta = Label.objects.create(
            title='Oferta',
            css_class='danger',
            color='#dc3545'
        )
        
        popular = Label.objects.create(
            title='Popular',
            css_class='primary',
            color='#007bff'
        )

        # Crear categorías
        doboks = Category.objects.create(
            title='Doboks',
            slug='doboks',
            description='Uniformes tradicionales de Taekwondo'
        )
        
        protecciones = Category.objects.create(
            title='Protecciones',
            slug='protecciones',
            description='Equipo de protección para entrenamientos y competencias'
        )
        
        cinturones = Category.objects.create(
            title='Cinturones',
            slug='cinturones',
            description='Cinturones de todos los grados'
        )
        
        equipamiento = Category.objects.create(
            title='Equipamiento',
            slug='equipamiento',
            description='Accesorios y equipamiento para entrenamiento'
        )

        # URLs de imágenes de Unsplash relacionadas con artes marciales
        img_dobok = 'https://images.unsplash.com/photo-1555597408-26bc8e548a46?w=400&h=300&fit=crop'
        img_proteccion = 'https://images.unsplash.com/photo-1564415315949-7a0c4c73aab4?w=400&h=300&fit=crop'
        img_cinturon = 'https://images.unsplash.com/photo-1564415315967-6525907e952c?w=400&h=300&fit=crop'
        img_equipo = 'https://images.unsplash.com/photo-1549719386-74dfcbf7dbed?w=400&h=300&fit=crop'

        # Crear productos - Doboks (6 productos)
        products_data = [
            # DOBOKS
            {
                'title': 'Dobok Blanco Tradicional',
                'price': 15000,
                'discount_price': 12000,
                'category': doboks,
                'label': popular,
                'slug': 'dobok-blanco-tradicional',
                'description': 'Dobok tradicional de algodón 100%, ideal para principiantes. Incluye chaqueta, pantalón y cinturón blanco. Tallas: S, M, L, XL.',
            },
            {
                'title': 'Dobok Negro Avanzado',
                'price': 25000,
                'category': doboks,
                'label': nuevo,
                'slug': 'dobok-negro-avanzado',
                'description': 'Dobok profesional de alta calidad para cinturones negros. Material resistente y transpirable con cuello negro distintivo.',
            },
            {
                'title': 'Dobok Competencia WTF',
                'price': 35000,
                'discount_price': 28000,
                'category': doboks,
                'label': oferta,
                'slug': 'dobok-competencia-wtf',
                'description': 'Dobok oficial para competencias WTF. Cumple con todas las regulaciones internacionales. Material ligero y resistente.',
            },
            {
                'title': 'Dobok Infantil Blanco',
                'price': 10000,
                'category': doboks,
                'slug': 'dobok-infantil-blanco',
                'description': 'Dobok especialmente diseñado para niños. Material suave y cómodo. Tallas: 110cm a 150cm.',
            },
            {
                'title': 'Dobok Premium Bordado',
                'price': 30000,
                'category': doboks,
                'label': nuevo,
                'slug': 'dobok-premium-bordado',
                'description': 'Dobok de lujo con bordados personalizados. Incluye bordado del nombre y escuela. Material premium de alta durabilidad.',
            },
            {
                'title': 'Dobok Verano Ligero',
                'price': 18000,
                'discount_price': 14000,
                'category': doboks,
                'label': oferta,
                'slug': 'dobok-verano-ligero',
                'description': 'Dobok ultra ligero ideal para entrenamientos en verano. Material transpirable de secado rápido.',
            },

            # PROTECCIONES (8 productos)
            {
                'title': 'Set Completo de Protecciones',
                'price': 18000,
                'discount_price': 15000,
                'category': protecciones,
                'label': popular,
                'slug': 'set-completo-protecciones',
                'description': 'Set completo incluye: peto, casco, protector bucal, protectores de antebrazos, espinilleras y protector inguinal. Disponible en rojo y azul.',
            },
            {
                'title': 'Casco Protector Profesional',
                'price': 8000,
                'category': protecciones,
                'slug': 'casco-protector-profesional',
                'description': 'Casco de alta protección con acolchado interno de espuma de alta densidad. Disponible en rojo y azul. Tallas: S, M, L.',
            },
            {
                'title': 'Peto Electrónico Daedo',
                'price': 45000,
                'category': protecciones,
                'label': nuevo,
                'slug': 'peto-electronico-daedo',
                'description': 'Peto electrónico oficial Daedo para competencias. Sistema de puntuación automático. Homologado WTF.',
            },
            {
                'title': 'Espinilleras y Empeineras',
                'price': 5000,
                'discount_price': 4000,
                'category': protecciones,
                'label': oferta,
                'slug': 'espinilleras-empeineras',
                'description': 'Protección completa para piernas y pies. Material de espuma de alta densidad con velcro ajustable.',
            },
            {
                'title': 'Protector Bucal Doble',
                'price': 2500,
                'category': protecciones,
                'slug': 'protector-bucal-doble',
                'description': 'Protector bucal de doble capa moldeable. Máxima protección para dientes y encías. Incluye estuche.',
            },
            {
                'title': 'Guantes de Taekwondo',
                'price': 4500,
                'category': protecciones,
                'slug': 'guantes-taekwondo',
                'description': 'Guantes acolchados para sparring. Material sintético resistente. Tallas: S, M, L.',
            },
            {
                'title': 'Protector Inguinal',
                'price': 3000,
                'category': protecciones,
                'slug': 'protector-inguinal',
                'description': 'Protector inguinal anatómico de alta protección. Material rígido con acolchado interno.',
            },
            {
                'title': 'Peto Reversible Rojo/Azul',
                'price': 12000,
                'discount_price': 9500,
                'category': protecciones,
                'label': popular,
                'slug': 'peto-reversible',
                'description': 'Peto reversible para entrenamientos. Un lado rojo, otro azul. Material lavable y resistente.',
            },

            # CINTURONES (10 productos)
            {
                'title': 'Cinturón Blanco',
                'price': 1500,
                'category': cinturones,
                'slug': 'cinturon-blanco',
                'description': 'Cinturón blanco para principiantes. 100% algodón. Longitudes: 220cm, 240cm, 260cm, 280cm.',
            },
            {
                'title': 'Cinturón Amarillo',
                'price': 1500,
                'category': cinturones,
                'slug': 'cinturon-amarillo',
                'description': 'Cinturón amarillo 10º Gup. Material resistente de alta calidad.',
            },
            {
                'title': 'Cinturón Amarillo-Verde',
                'price': 1600,
                'category': cinturones,
                'slug': 'cinturon-amarillo-verde',
                'description': 'Cinturón amarillo con punta verde 8º Gup. Material premium.',
            },
            {
                'title': 'Cinturón Verde',
                'price': 1800,
                'category': cinturones,
                'slug': 'cinturon-verde',
                'description': 'Cinturón verde 6º Gup. Alta calidad y durabilidad.',
            },
            {
                'title': 'Cinturón Verde-Azul',
                'price': 1800,
                'category': cinturones,
                'slug': 'cinturon-verde-azul',
                'description': 'Cinturón verde con punta azul 5º Gup. Material resistente.',
            },
            {
                'title': 'Cinturón Azul',
                'price': 1800,
                'category': cinturones,
                'slug': 'cinturon-azul',
                'description': 'Cinturón azul 4º Gup. Material premium de larga duración.',
            },
            {
                'title': 'Cinturón Azul-Rojo',
                'price': 2000,
                'category': cinturones,
                'slug': 'cinturon-azul-rojo',
                'description': 'Cinturón azul con punta roja 3º Gup. Excelente calidad.',
            },
            {
                'title': 'Cinturón Rojo',
                'price': 2000,
                'category': cinturones,
                'slug': 'cinturon-rojo',
                'description': 'Cinturón rojo 2º Gup. Material de alta resistencia.',
            },
            {
                'title': 'Cinturón Rojo-Negro',
                'price': 2500,
                'category': cinturones,
                'slug': 'cinturon-rojo-negro',
                'description': 'Cinturón rojo con punta negra 1º Gup. Preparación para Dan.',
            },
            {
                'title': 'Cinturón Negro 1º Dan',
                'price': 3500,
                'category': cinturones,
                'label': popular,
                'slug': 'cinturon-negro-1-dan',
                'description': 'Cinturón negro 1º Dan bordado. Incluye bordado personalizado del nombre y escuela. Material premium.',
            },

            # EQUIPAMIENTO (12 productos)
            {
                'title': 'Raquetas de Pateo (Par)',
                'price': 6000,
                'category': equipamiento,
                'slug': 'raquetas-pateo',
                'description': 'Par de raquetas acolchadas para práctica de patadas. Ideales para entrenamiento de precisión y potencia.',
            },
            {
                'title': 'Bolso Deportivo Taekwondo',
                'price': 4500,
                'discount_price': 3500,
                'category': equipamiento,
                'label': oferta,
                'slug': 'bolso-deportivo',
                'description': 'Bolso espacioso con compartimentos para dobok, protecciones y accesorios. Material resistente al agua.',
            },
            {
                'title': 'Manoplas de Golpeo',
                'price': 5500,
                'category': equipamiento,
                'slug': 'manoplas-golpeo',
                'description': 'Manoplas curvas para práctica de golpes. Material de cuero sintético de alta calidad.',
            },
            {
                'title': 'Saco de Boxeo 1.5m',
                'price': 22000,
                'category': equipamiento,
                'label': nuevo,
                'slug': 'saco-boxeo',
                'description': 'Saco de boxeo de 1.5 metros, relleno de tela comprimida. Incluye cadena y gancho de techo.',
            },
            {
                'title': 'Vendas para Manos (Par)',
                'price': 1200,
                'category': equipamiento,
                'slug': 'vendas-manos',
                'description': 'Vendas elásticas de 3 metros para protección de manos y muñecas. Material transpirable.',
            },
            {
                'title': 'Escudo de Pateo Grande',
                'price': 8500,
                'category': equipamiento,
                'slug': 'escudo-pateo-grande',
                'description': 'Escudo grande para práctica de patadas potentes. Acolchado grueso con asas reforzadas.',
            },
            {
                'title': 'Colchoneta de Entrenamiento',
                'price': 15000,
                'category': equipamiento,
                'label': nuevo,
                'slug': 'colchoneta-entrenamiento',
                'description': 'Colchoneta plegable de 2x1 metros. Ideal para práctica de caídas y acrobacias. Grosor 5cm.',
            },
            {
                'title': 'Cuerda para Saltar',
                'price': 800,
                'category': equipamiento,
                'slug': 'cuerda-saltar',
                'description': 'Cuerda de saltar profesional con contador digital. Longitud ajustable.',
            },
            {
                'title': 'Banda Elástica Set x3',
                'price': 2500,
                'category': equipamiento,
                'slug': 'bandas-elasticas',
                'description': 'Set de 3 bandas elásticas de diferentes resistencias. Ideal para calentamiento y flexibilidad.',
            },
            {
                'title': 'Espejo Portátil para Técnica',
                'price': 12000,
                'discount_price': 9000,
                'category': equipamiento,
                'label': oferta,
                'slug': 'espejo-portatil',
                'description': 'Espejo grande plegable para corregir técnica. Dimensiones: 120x60cm.',
            },
            {
                'title': 'Cronómetro Digital',
                'price': 3500,
                'category': equipamiento,
                'slug': 'cronometro-digital',
                'description': 'Cronómetro digital con función de intervalos. Ideal para entrenamientos programados.',
            },
            {
                'title': 'Botella Deportiva 1L',
                'price': 1500,
                'category': equipamiento,
                'slug': 'botella-deportiva',
                'description': 'Botella deportiva de 1 litro con diseño de Taekwondo. Material libre de BPA.',
            },
        ]

        for product in products_data:
            Item.objects.create(
                title=product['title'],
                price=product['price'],
                discount_price=product.get('discount_price'),
                category=product['category'],
                label=product.get('label'),
                slug=product['slug'],
                description=product['description'],
                currency='ARS'
            )

        self.stdout.write(self.style.SUCCESS(f'✅ Base de datos poblada exitosamente!'))
        self.stdout.write(self.style.SUCCESS(f'   - {Category.objects.count()} categorías creadas'))
        self.stdout.write(self.style.SUCCESS(f'   - {Label.objects.count()} etiquetas creadas'))
        self.stdout.write(self.style.SUCCESS(f'   - {Item.objects.count()} productos creados'))

