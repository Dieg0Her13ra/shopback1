"""
Django management command to import SEPOMEX postal code catalog.

File structure (pipe-delimited):
Line 1: Disclaimer
Line 2: Headers
Lines 3+: Data

Columns:
0:  d_codigo (zipcode code)
1:  d_asenta (settlement name)
2:  d_tipo_asenta (settlement type)
3:  D_mnpio (municipality name)
4:  d_estado (state name)
5:  d_ciudad (city name)
6:  d_CP (main zipcode)
7:  c_estado (state code)
8:  c_oficina (office code)
9:  c_CP (empty)
10: c_tipo_asenta (settlement type code)
11: c_mnpio (municipality code)
12: id_asenta_cpcons (settlement id)
13: d_zona (zone: Urbano/Rural)
14: c_cve_ciudad (city code)
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from shipping.models import (
    Country, State, Municipality, City,
    Zipcode, SettlementType, Settlement
)
import os


class Command(BaseCommand):
    help = 'Import SEPOMEX postal code catalog from txt file'

    def add_arguments(self, parser):
        parser.add_argument(
            'file_path',
            type=str,
            help='Path to the SEPOMEX catalog txt file'
        )
        parser.add_argument(
            '--limit',
            type=int,
            default=None,
            help='Limit number of records to import (for testing)'
        )

    def handle(self, *args, **options):
        file_path = options['file_path']
        limit = options.get('limit')

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        self.stdout.write(self.style.SUCCESS(
            f'Starting import from: {file_path}'))

        # Caches to avoid repeated database queries
        countries = {}
        states = {}
        municipalities = {}
        cities = {}
        zipcodes = {}
        settlement_types = {}

        total_lines = 0
        imported = 0
        skipped = 0
        errors = 0

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # Skip first two lines (disclaimer and header)
                next(f)
                next(f)

                with transaction.atomic():
                    # Create Mexico country first
                    mexico, _ = Country.objects.get_or_create(
                        code='MEX',
                        defaults={'name': 'México'}
                    )
                    countries['MEX'] = mexico
                    self.stdout.write(
                        self.style.SUCCESS('Created/Found Mexico'))

                    for line_num, line in enumerate(f, start=3):
                        if limit and imported >= limit:
                            self.stdout.write(
                                self.style.WARNING(
                                    f'Reached limit of {limit} records')
                            )
                            break

                        total_lines += 1
                        line = line.strip()

                        if not line:
                            skipped += 1
                            continue

                        try:
                            parts = line.split('|')

                            if len(parts) < 15:
                                self.stderr.write(
                                    f'Line {line_num}: Invalid format (not enough columns)'
                                )
                                errors += 1
                                continue

                            # Extract data
                            zipcode_code = parts[0].strip()
                            settlement_name = parts[1].strip()
                            settlement_type_name = parts[2].strip()
                            municipality_name = parts[3].strip()
                            state_name = parts[4].strip()
                            city_name = parts[5].strip(
                            ) if parts[5].strip() else None

                            # Skip if essential data is missing
                            if not all([zipcode_code, settlement_name,
                                        settlement_type_name, municipality_name, state_name]):
                                skipped += 1
                                continue

                            # 1. Get or create State
                            state_key = state_name
                            if state_key not in states:
                                state, _ = State.objects.get_or_create(
                                    name=state_name,
                                    country=mexico,
                                    defaults={'name': state_name}
                                )
                                states[state_key] = state

                            state = states[state_key]

                            # 2. Get or create Municipality
                            municipality_key = (state_name, municipality_name)
                            if municipality_key not in municipalities:
                                municipality, _ = Municipality.objects.get_or_create(
                                    name=municipality_name,
                                    state=state,
                                    defaults={'name': municipality_name}
                                )
                                municipalities[municipality_key] = municipality

                            municipality = municipalities[municipality_key]

                            # 3. Get or create City (if provided)
                            city = None
                            if city_name:
                                city_key = (municipality_name, city_name)
                                if city_key not in cities:
                                    city, _ = City.objects.get_or_create(
                                        name=city_name,
                                        municipality=municipality,
                                        defaults={'name': city_name}
                                    )
                                    cities[city_key] = city
                                city = cities[city_key]

                            # 4. Get or create Zipcode
                            zipcode_key = (zipcode_code, municipality_name)
                            if zipcode_key not in zipcodes:
                                zipcode, _ = Zipcode.objects.get_or_create(
                                    code=zipcode_code,
                                    municipality=municipality,
                                    defaults={'code': zipcode_code}
                                )
                                zipcodes[zipcode_key] = zipcode

                            zipcode = zipcodes[zipcode_key]

                            # 5. Get or create SettlementType
                            if settlement_type_name not in settlement_types:
                                settlement_type, _ = SettlementType.objects.get_or_create(
                                    name=settlement_type_name,
                                    defaults={'name': settlement_type_name}
                                )
                                settlement_types[settlement_type_name] = settlement_type

                            settlement_type = settlement_types[settlement_type_name]

                            # 6. Create Settlement
                            settlement, created = Settlement.objects.get_or_create(
                                name=settlement_name,
                                settlement_type=settlement_type,
                                zipcode=zipcode,
                                defaults={
                                    'city': city,
                                }
                            )

                            if created:
                                imported += 1
                            else:
                                skipped += 1

                            # Progress indicator
                            if imported % 1000 == 0 and imported > 0:
                                self.stdout.write(
                                    self.style.SUCCESS(
                                        f'Processed {total_lines} lines, '
                                        f'imported {imported} settlements...'
                                    )
                                )

                        except Exception as e:
                            self.stderr.write(
                                f'Line {line_num}: Error - {str(e)}'
                            )
                            errors += 1
                            continue

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Fatal error: {str(e)}'))
            raise

        # Final summary
        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('Import completed!'))
        self.stdout.write(self.style.SUCCESS('='*50))
        self.stdout.write(f'Total lines processed: {total_lines}')
        self.stdout.write(self.style.SUCCESS(
            f'Successfully imported: {imported}'))
        self.stdout.write(self.style.WARNING(
            f'Skipped (duplicates): {skipped}'))
        self.stdout.write(self.style.ERROR(f'Errors: {errors}'))
        self.stdout.write(self.style.SUCCESS('\nDatabase statistics:'))
        self.stdout.write(f'  Countries: {Country.objects.count()}')
        self.stdout.write(f'  States: {State.objects.count()}')
        self.stdout.write(f'  Municipalities: {Municipality.objects.count()}')
        self.stdout.write(f'  Cities: {City.objects.count()}')
        self.stdout.write(f'  Zipcodes: {Zipcode.objects.count()}')
        self.stdout.write(
            f'  Settlement Types: {SettlementType.objects.count()}')
        self.stdout.write(f'  Settlements: {Settlement.objects.count()}')
