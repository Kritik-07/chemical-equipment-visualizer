import pandas as pd
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status, permissions
from .models import Dataset, Equipment
from .serializers import DatasetSerializer, EquipmentSerializer
from django.db.models import Avg, Count
from django.contrib.auth.models import User

class UploadView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES['file']
        if not file_obj.name.endswith('.csv'):
            return Response({'error': 'File must be a CSV'}, status=status.HTTP_400_BAD_REQUEST)

        dataset = Dataset.objects.create(
            user=request.user,
            filename=file_obj.name
        )

        try:
            df = pd.read_csv(file_obj)
            # Expected columns: Equipment Name, Type, Flowrate, Pressure, Temperature
            required_columns = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
            if not all(col in df.columns for col in required_columns):
                dataset.delete()
                return Response({'error': f'Missing columns. Required: {required_columns}'}, status=status.HTTP_400_BAD_REQUEST)

            equipment_list = []
            for _, row in df.iterrows():
                equipment_list.append(Equipment(
                    dataset=dataset,
                    equipment_name=row['Equipment Name'],
                    equipment_type=row['Type'],
                    flowrate=row['Flowrate'],
                    pressure=row['Pressure'],
                    temperature=row['Temperature']
                ))
            
            Equipment.objects.bulk_create(equipment_list)
            
            return Response(DatasetSerializer(dataset).data, status=status.HTTP_201_CREATED)

        except Exception as e:
            dataset.delete()
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class SummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, dataset_id, *args, **kwargs):
        try:
            dataset = Dataset.objects.get(id=dataset_id, user=request.user)
        except Dataset.DoesNotExist:
            return Response({'error': 'Dataset not found'}, status=status.HTTP_404_NOT_FOUND)

        equipment = dataset.equipment.all()
        total_count = equipment.count()
        
        avg_flowrate = equipment.aggregate(Avg('flowrate'))['flowrate__avg']
        avg_pressure = equipment.aggregate(Avg('pressure'))['pressure__avg']
        avg_temperature = equipment.aggregate(Avg('temperature'))['temperature__avg']
        
        type_distribution = equipment.values('equipment_type').annotate(count=Count('equipment_type'))

        data = {
            'dataset_id': dataset.id,
            'filename': dataset.filename,
            'total_count': total_count,
            'averages': {
                'flowrate': avg_flowrate,
                'pressure': avg_pressure,
                'temperature': avg_temperature
            },
            'type_distribution': type_distribution
        }
        return Response(data)

class HistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        datasets = Dataset.objects.filter(user=request.user).order_by('-upload_date')[:5]
        serializer = DatasetSerializer(datasets, many=True)
        return Response(serializer.data)

from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io

class ReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, dataset_id, *args, **kwargs):
        try:
            dataset = Dataset.objects.get(id=dataset_id, user=request.user)
        except Dataset.DoesNotExist:
            return Response({'error': 'Dataset not found'}, status=status.HTTP_404_NOT_FOUND)

        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        p.drawString(100, height - 50, f"Report for Dataset: {dataset.filename}")
        p.drawString(100, height - 70, f"Uploaded by: {dataset.user.username}")
        p.drawString(100, height - 90, f"Date: {dataset.upload_date}")

        equipment = dataset.equipment.all()
        y = height - 130
        p.drawString(100, y, "Summary Statistics:")
        y -= 20
        
        avg_flowrate = equipment.aggregate(Avg('flowrate'))['flowrate__avg']
        avg_pressure = equipment.aggregate(Avg('pressure'))['pressure__avg']
        avg_temperature = equipment.aggregate(Avg('temperature'))['temperature__avg']

        p.drawString(120, y, f"Total Equipment: {equipment.count()}")
        y -= 20
        p.drawString(120, y, f"Avg Flowrate: {avg_flowrate:.2f}")
        y -= 20
        p.drawString(120, y, f"Avg Pressure: {avg_pressure:.2f}")
        y -= 20
        p.drawString(120, y, f"Avg Temperature: {avg_temperature:.2f}")

        p.showPage()
        p.save()

        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf')

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email')

        if not username or not password:
            return Response({'error': 'Username and password are required'}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, email=email, password=password)
        return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)
