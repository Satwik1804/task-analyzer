from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .serializers import TaskInputSerializer
from .scoring import compute_scores
from .models import Task


@method_decorator(csrf_exempt, name="dispatch")
class AnalyzeTasksView(APIView):
    """
    POST /api/tasks/analyze/
    """

    def post(self, request):
        strategy = request.data.get("strategy", "smart_balance")
        tasks_data = request.data.get("tasks", [])

        serializer = TaskInputSerializer(data=tasks_data, many=True)
        if not serializer.is_valid():
            return Response(
                {"errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        validated_tasks = serializer.validated_data
        scored_tasks = compute_scores(validated_tasks, strategy=strategy)

        return Response(
            {"strategy": strategy, "tasks": scored_tasks},
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_exempt, name="dispatch")
class SuggestTasksView(APIView):
    """
    GET /api/tasks/suggest/?strategy=smart_balance
    """

    def get(self, request):
        strategy = request.query_params.get("strategy", "smart_balance")
        qs = Task.objects.all()
        if not qs.exists():
            return Response(
                {"detail": "No tasks in database. Create some tasks via admin."},
                status=status.HTTP_200_OK,
            )

        tasks_payload = []
        for t in qs:
            tasks_payload.append({
                "id": str(t.id),
                "title": t.title,
                "due_date": t.due_date,
                "estimated_hours": t.estimated_hours,
                "importance": t.importance,
                "dependencies": [str(dep.id) for dep in t.dependencies.all()],
            })

        scored = compute_scores(tasks_payload, strategy=strategy)
        top3 = scored[:3]
        return Response(
            {"strategy": strategy, "suggested": top3},
            status=status.HTTP_200_OK,
        )
