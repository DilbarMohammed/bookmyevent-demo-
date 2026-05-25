from decimal import Decimal
from datetime import time, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from event.models import Booking, Event, User


class Command(BaseCommand):
    help = 'Create realistic demo data for BookMyEvent development and testing.'

    ORGANIZER_PASSWORD = 'Demo@12345'
    USER_PASSWORD = 'Demo@12345'

    ORGANIZERS = [
        {
            'username': 'demo_org_pulse',
            'email': 'pulse@example.com',
            'first_name': 'Pulse',
            'last_name': 'Collective',
            'phone': '9000011111',
            'address': 'MG Road, Bengaluru',
        },
        {
            'username': 'demo_org_nova',
            'email': 'nova@example.com',
            'first_name': 'Nova',
            'last_name': 'Events',
            'phone': '9000022222',
            'address': 'Hitech City, Hyderabad',
        },
        {
            'username': 'demo_org_campus',
            'email': 'campus@example.com',
            'first_name': 'Campus',
            'last_name': 'Connect',
            'phone': '9000033333',
            'address': 'Anna Salai, Chennai',
        },
        {
            'username': 'demo_org_summit',
            'email': 'summit@example.com',
            'first_name': 'Summit',
            'last_name': 'Works',
            'phone': '9000044444',
            'address': 'BKC, Mumbai',
        },
    ]

    ATTENDEES = [
        ('demo_user_aarav', 'Aarav', 'Mehta', 'aarav@example.com'),
        ('demo_user_ananya', 'Ananya', 'Rao', 'ananya@example.com'),
        ('demo_user_kabir', 'Kabir', 'Shah', 'kabir@example.com'),
        ('demo_user_mira', 'Mira', 'Nair', 'mira@example.com'),
        ('demo_user_riya', 'Riya', 'Kapoor', 'riya@example.com'),
    ]

    EVENTS = [
        {
            'title': 'Neon Nights Music Fest',
            'category': 'music',
            'venue': 'Phoenix Arena, Mumbai',
            'days': 8,
            'time': '18:30',
            'total_seats': 850,
            'price': '1499.00',
            'organizer': 'demo_org_pulse',
            'accent': '#8b5cf6',
            'description': 'A high-energy evening of indie bands, electronic sets, food stalls, and immersive stage lighting for music lovers.',
        },
        {
            'title': 'AI Builders Tech Summit',
            'category': 'tech',
            'venue': 'KTPO Convention Hall, Bengaluru',
            'days': 11,
            'time': '10:00',
            'total_seats': 420,
            'price': '2499.00',
            'organizer': 'demo_org_nova',
            'accent': '#0ea5e9',
            'description': 'A practical summit for developers and founders exploring AI tools, product workflows, automation, and responsible deployment.',
        },
        {
            'title': 'Startup Growth Business Forum',
            'category': 'business',
            'venue': 'BKC Business Centre, Mumbai',
            'days': 14,
            'time': '09:30',
            'total_seats': 260,
            'price': '1999.00',
            'organizer': 'demo_org_summit',
            'accent': '#14b8a6',
            'description': 'Founders, operators, and investors discuss growth strategy, funding readiness, customer acquisition, and team building.',
        },
        {
            'title': 'Python Web Workshop',
            'category': 'workshop',
            'venue': 'T-Hub Learning Studio, Hyderabad',
            'days': 17,
            'time': '11:00',
            'total_seats': 80,
            'price': '799.00',
            'organizer': 'demo_org_nova',
            'accent': '#22c55e',
            'description': 'A hands-on beginner-friendly workshop covering Django basics, templates, forms, authentication, and deployment preparation.',
        },
        {
            'title': 'City Premier Football Cup',
            'category': 'sports',
            'venue': 'Jawaharlal Nehru Stadium, Delhi',
            'days': 20,
            'time': '19:00',
            'total_seats': 1200,
            'price': '599.00',
            'organizer': 'demo_org_pulse',
            'accent': '#16a34a',
            'description': 'An evening football showdown featuring local clubs, halftime performances, fan zones, and family seating.',
        },
        {
            'title': 'Ignite College Fest',
            'category': 'college_fest',
            'venue': 'Starlight University Campus, Pune',
            'days': 23,
            'time': '15:00',
            'total_seats': 1500,
            'price': '399.00',
            'organizer': 'demo_org_campus',
            'accent': '#f97316',
            'description': 'A full-day college festival with cultural performances, project showcases, food courts, fashion events, and DJ night.',
        },
        {
            'title': 'Pro League Gaming Arena',
            'category': 'gaming',
            'venue': 'E-Sports Dome, Chennai',
            'days': 25,
            'time': '13:00',
            'total_seats': 500,
            'price': '699.00',
            'organizer': 'demo_org_campus',
            'accent': '#ef4444',
            'description': 'Competitive gaming brackets, creator meetups, console lounges, speed runs, and live commentary on the main stage.',
        },
        {
            'title': 'Taste Trail Food Festival',
            'category': 'food_festival',
            'venue': 'Riverfront Grounds, Ahmedabad',
            'days': 28,
            'time': '17:00',
            'total_seats': 900,
            'price': '299.00',
            'organizer': 'demo_org_summit',
            'accent': '#eab308',
            'description': 'Regional street food, dessert counters, chef demos, tasting passes, and live acoustic sessions in one weekend market.',
        },
        {
            'title': 'Cloud Native Conference',
            'category': 'tech',
            'venue': 'World Trade Center, Kochi',
            'days': 31,
            'time': '10:30',
            'total_seats': 350,
            'price': '1799.00',
            'organizer': 'demo_org_nova',
            'accent': '#2563eb',
            'description': 'Learn container workflows, observability, CI/CD patterns, security practices, and scaling lessons from engineering teams.',
        },
        {
            'title': 'Acoustic Sundown Sessions',
            'category': 'music',
            'venue': 'Lakeside Amphitheatre, Udaipur',
            'days': 34,
            'time': '18:00',
            'total_seats': 300,
            'price': '899.00',
            'organizer': 'demo_org_pulse',
            'accent': '#a855f7',
            'description': 'An intimate outdoor concert with singer-songwriters, folk fusion acts, warm lighting, and lakeside seating.',
        },
        {
            'title': 'Women in Leadership Forum',
            'category': 'business',
            'venue': 'Grand Orchid Hall, Jaipur',
            'days': 36,
            'time': '10:00',
            'total_seats': 220,
            'price': '1199.00',
            'organizer': 'demo_org_summit',
            'accent': '#db2777',
            'description': 'Panels and networking sessions focused on leadership, career growth, entrepreneurship, and workplace inclusion.',
        },
        {
            'title': 'Design Thinking Bootcamp',
            'category': 'workshop',
            'venue': 'Create Lab, Bengaluru',
            'days': 39,
            'time': '09:45',
            'total_seats': 70,
            'price': '999.00',
            'organizer': 'demo_org_nova',
            'accent': '#06b6d4',
            'description': 'A practical bootcamp where participants learn research, ideation, prototyping, testing, and presentation techniques.',
        },
        {
            'title': 'Marathon Expo Weekend',
            'category': 'sports',
            'venue': 'Marine Drive Promenade, Mumbai',
            'days': 42,
            'time': '06:00',
            'total_seats': 2000,
            'price': '499.00',
            'organizer': 'demo_org_pulse',
            'accent': '#10b981',
            'description': 'Race-day registrations, fitness stalls, running clubs, nutrition talks, warm-up sessions, and community activities.',
        },
        {
            'title': 'Campus Hack Carnival',
            'category': 'college_fest',
            'venue': 'National Tech College, Coimbatore',
            'days': 45,
            'time': '09:00',
            'total_seats': 600,
            'price': '349.00',
            'organizer': 'demo_org_campus',
            'accent': '#6366f1',
            'description': 'A student hackathon and cultural carnival featuring product challenges, mentor hours, food popups, and prize demos.',
        },
        {
            'title': 'Retro Arcade Championship',
            'category': 'gaming',
            'venue': 'Pixel Playhouse, Pune',
            'days': 48,
            'time': '16:00',
            'total_seats': 250,
            'price': '449.00',
            'organizer': 'demo_org_campus',
            'accent': '#f43f5e',
            'description': 'Classic arcade battles, leaderboard contests, retro console booths, team challenges, and collector merchandise.',
        },
        {
            'title': 'Biryani and BBQ Carnival',
            'category': 'food_festival',
            'venue': 'People Plaza, Hyderabad',
            'days': 51,
            'time': '18:30',
            'total_seats': 1100,
            'price': '349.00',
            'organizer': 'demo_org_summit',
            'accent': '#f59e0b',
            'description': 'A flavorful festival bringing together regional biryani makers, BBQ counters, live grills, desserts, and music.',
        },
        {
            'title': 'Cybersecurity Essentials Workshop',
            'category': 'tech',
            'venue': 'InfoPark Training Centre, Kochi',
            'days': 55,
            'time': '10:00',
            'total_seats': 90,
            'price': '1299.00',
            'organizer': 'demo_org_nova',
            'accent': '#0891b2',
            'description': 'A focused workshop on secure coding, password safety, phishing awareness, basic threat modeling, and web app hardening.',
        },
        {
            'title': 'Indie Makers Market',
            'category': 'business',
            'venue': 'Kala Ghoda Art Square, Mumbai',
            'days': 59,
            'time': '12:00',
            'total_seats': 450,
            'price': '199.00',
            'organizer': 'demo_org_summit',
            'accent': '#7c3aed',
            'description': 'Independent creators showcase handmade goods, creative services, small brands, pop-up stores, and founder stories.',
        },
    ]

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Remove demo events, demo bookings, demo images, and demo users before seeding.',
        )
        parser.add_argument(
            '--no-bookings',
            action='store_true',
            help='Create demo users and events without creating demo bookings.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            self.reset_demo_data()

        organizers = self.create_organizers()
        attendees = self.create_attendees()
        events = self.create_events(organizers)

        bookings_created = 0
        if not options['no_bookings']:
            bookings_created = self.create_bookings(attendees, events)

        self.stdout.write(self.style.SUCCESS('Demo data ready.'))
        self.stdout.write(f'Organizers: {len(organizers)}')
        self.stdout.write(f'Demo users: {len(attendees)}')
        self.stdout.write(f'Events: {len(events)}')
        self.stdout.write(f'Bookings created: {bookings_created}')
        self.stdout.write(f'Default demo password: {self.ORGANIZER_PASSWORD}')

    def reset_demo_data(self):
        demo_events = Event.objects.filter(organizer__username__startswith='demo_org_')
        demo_event_count = demo_events.count()
        Booking.objects.filter(event__in=demo_events).delete()
        demo_events.delete()
        User.objects.filter(username__startswith='demo_org_').delete()
        User.objects.filter(username__startswith='demo_user_').delete()
        self.stdout.write(f'Reset removed {demo_event_count} demo events and related demo data.')

    def create_organizers(self):
        organizers = {}
        for data in self.ORGANIZERS:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'phone': data['phone'],
                    'address': data['address'],
                    'role': 'organizer',
                },
            )
            if created:
                user.set_password(self.ORGANIZER_PASSWORD)
                user.save()
            elif user.role != 'organizer':
                user.role = 'organizer'
                user.save(update_fields=['role'])
            organizers[user.username] = user
        return organizers

    def create_attendees(self):
        attendees = []
        for username, first_name, last_name, email in self.ATTENDEES:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                    'phone': '9111100000',
                    'address': 'Demo City',
                    'role': 'user',
                },
            )
            if created:
                user.set_password(self.USER_PASSWORD)
                user.save()
            attendees.append(user)
        return attendees

    def create_events(self, organizers):
        events = []
        today = timezone.localdate()
        for index, data in enumerate(self.EVENTS, start=1):
            slug = slugify(data['title'])
            image_name = self.create_demo_image(data, index)
            event, _ = Event.objects.update_or_create(
                slug=slug,
                defaults={
                    'title': data['title'],
                    'description': data['description'],
                    'category': data['category'],
                    'venue': data['venue'],
                    'date': today + timedelta(days=data['days']),
                    'time': self.parse_time(data['time']),
                    'total_seats': data['total_seats'],
                    'available_seats': data['total_seats'],
                    'price': Decimal(data['price']),
                    'image': image_name,
                    'organizer': organizers[data['organizer']],
                },
            )
            events.append(event)
        return events

    def parse_time(self, value):
        hour, minute = value.split(':')
        return time(hour=int(hour), minute=int(minute))

    def create_bookings(self, attendees, events):
        created_count = 0
        booking_plan = [
            (0, 0, 2), (1, 1, 1), (2, 2, 3), (3, 3, 1), (4, 4, 2),
            (0, 5, 4), (1, 6, 2), (2, 7, 2), (3, 8, 1), (4, 9, 3),
            (0, 10, 1), (1, 11, 2), (2, 12, 2), (3, 13, 3), (4, 14, 1),
        ]

        for user_index, event_index, tickets in booking_plan:
            user = attendees[user_index]
            event = events[event_index]
            booking, created = Booking.objects.get_or_create(
                user=user,
                event=event,
                booking_status='confirmed',
                defaults={'tickets': tickets},
            )
            if created:
                event.reduce_available_seats(tickets)
                created_count += 1
            elif booking.tickets != tickets:
                old_tickets = booking.tickets
                booking.tickets = tickets
                booking.save()
                event.available_seats = max(0, event.available_seats + old_tickets - tickets)
                event.save(update_fields=['available_seats'])
        return created_count

    def create_demo_image(self, event_data, index):
        directory = settings.MEDIA_ROOT / 'events' / 'demo'
        directory.mkdir(parents=True, exist_ok=True)
        filename = f'{slugify(event_data["title"])}.svg'
        path = directory / filename
        label = event_data['category'].replace('_', ' ').title()
        title = event_data['title']
        accent = event_data['accent']
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="720" viewBox="0 0 1200 720">
  <rect width="1200" height="720" fill="#111827"/>
  <rect x="60" y="60" width="1080" height="600" rx="36" fill="{accent}" opacity="0.24"/>
  <circle cx="1010" cy="140" r="120" fill="{accent}" opacity="0.36"/>
  <circle cx="180" cy="600" r="150" fill="#ffffff" opacity="0.08"/>
  <text x="90" y="150" font-family="Arial, sans-serif" font-size="42" font-weight="700" fill="#ffffff">{label}</text>
  <text x="90" y="330" font-family="Arial, sans-serif" font-size="68" font-weight="800" fill="#ffffff">{title}</text>
  <text x="90" y="430" font-family="Arial, sans-serif" font-size="30" fill="#dbeafe">BookMyEvent Demo #{index}</text>
</svg>'''
        path.write_text(svg, encoding='utf-8')
        return f'events/demo/{filename}'
