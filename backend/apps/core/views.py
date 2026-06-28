from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import viewsets
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import subprocess
from .models import Task
from .serializers import TaskSerializer

# ------ Broadcast / System Health ------
@api_view(['POST'])
def broadcast(request):
    data = request.data
    msg_type = data.get("type", "log")
    payload = data.get("payload", {})
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)("agent_group", {
        "type": msg_type,
        **payload
    })
    return Response({"status": "ok"})

@api_view(['GET'])
def system_health(request):
    import psutil
    return Response({
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage('/').percent,
    })

# ------ REST API ------
class TaskViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

# ------ Agent Runner ------
@api_view(['POST'])
def run_agent_task(request):
    task = request.data.get('task', '')
    if not task:
        return Response({"error": "Task is required"}, status=400)
    cmd = [
        "docker", "compose", "-f", "/workspace/docker-compose.yml",
        "run", "--rm", "-e", f"AGENT_TASK={task}", "agent", "python", "/app/run_task.py"
    ]
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Response({"status": "Agent started", "task": task})
