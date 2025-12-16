import csv
from datetime import datetime
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from monitoring.models import Device, Reading


class Command(BaseCommand):
    help = 'Load device readings from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str)

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        
        try:
            self.stdout.write(f'Processing {csv_file}...')
            
            created = 0
            skipped = 0
            errors = 0
            
            with open(csv_file, 'r') as f:
                reader = csv.DictReader(f)
                
                required = {'device_name', 'timestamp', 'power', 'status'}
                if not required.issubset(set(reader.fieldnames or [])):
                    raise CommandError(f'CSV must contain: {", ".join(required)}')
                
                for i, row in enumerate(reader, start=2):
                    try:
                        name = row['device_name'].strip()
                        ts_str = row['timestamp'].strip()
                        power_str = row['power'].strip()
                        status = row['status'].strip()
                        
                        if not name:
                            self.stderr.write(f'Row {i}: Missing device_name')
                            errors += 1
                            continue
                        
                        try:
                            ts = datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
                            if timezone.is_naive(ts):
                                ts = timezone.make_aware(ts)
                        except ValueError:
                            self.stderr.write(f'Row {i}: Invalid timestamp')
                            errors += 1
                            continue
                        
                        try:
                            power = float(power_str)
                            if power < 0:
                                self.stderr.write(f'Row {i}: Power must be >= 0')
                                errors += 1
                                continue
                        except ValueError:
                            self.stderr.write(f'Row {i}: Invalid power value')
                            errors += 1
                            continue
                        
                        if status not in ['OK', 'OFFLINE', 'ERROR']:
                            self.stderr.write(f'Row {i}: Invalid status')
                            errors += 1
                            continue
                        
                        device, _ = Device.objects.get_or_create(name=name)
                        
                        _, was_created = Reading.objects.get_or_create(
                            device=device,
                            timestamp=ts,
                            defaults={'power': power, 'status': status}
                        )
                        
                        if was_created:
                            created += 1
                        else:
                            skipped += 1
                    
                    except Exception as e:
                        self.stderr.write(f'Row {i}: {str(e)}')
                        errors += 1
                        continue
            
            self.stdout.write(
                self.style.SUCCESS(f'Created {created} readings, Skipped {skipped} duplicates')
            )
            
            if errors > 0:
                self.stdout.write(self.style.WARNING(f'Encountered {errors} errors'))
            
            self.stdout.write(self.style.SUCCESS(f'Successfully loaded data from {csv_file}'))
        
        except FileNotFoundError:
            raise CommandError(f'File not found: {csv_file}')
        except csv.Error as e:
            raise CommandError(f'CSV error: {str(e)}')
        except Exception as e:
            raise CommandError(f'Error: {str(e)}')

