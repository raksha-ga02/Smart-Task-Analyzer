from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Task, AlgorithmWeights
from .serializers import TaskSerializer
from .scoring import compute_task_score, detect_cycles, CircularDependencyError
from datetime import date


@api_view(['POST'])
def analyze_tasks(request):
    strategy = request.GET.get('strategy', 'smart_balance')

    tasks = request.data.get("tasks")
    if not isinstance(tasks, list):
        return Response({"error": "tasks must be a list"}, status=400)

    # Validate inputs
    serializer = TaskSerializer(data=tasks, many=True)
    serializer.is_valid(raise_exception=True)
    validated = serializer.validated_data

    # Assign temporary IDs for scoring
    tasks_with_ids = []
    for idx, t in enumerate(validated):
        t = dict(t)
        t["id"] = t.get("id", idx + 1)
        tasks_with_ids.append(t)

    tasks_by_id = {t["id"]: t for t in tasks_with_ids}

    try:
        detect_cycles(tasks_by_id)
    except CircularDependencyError as e:
        return Response({"error": str(e)}, status=400)

    results = []
    for t in tasks_with_ids:
        score, explanation = compute_task_score(t, tasks_by_id, strategy)
        t["score"] = score
        t["score_explanation"] = explanation
        results.append(t)

    results.sort(key=lambda x: x["score"], reverse=True)
    return Response({"tasks": results})


@api_view(['GET'])
def suggest_tasks(request):
    strategy = request.GET.get("strategy", "smart_balance")
    today = date.today()

    queryset = Task.objects.all()
    serializer = TaskSerializer(queryset, many=True)
    tasks = serializer.data

    tasks_by_id = {t["id"]: t for t in tasks}

    try:
        detect_cycles(tasks_by_id)
    except CircularDependencyError as e:
        return Response({"error": str(e)}, status=400)

    scored = []
    for t in tasks:
        score, explanation = compute_task_score(t, tasks_by_id, strategy)
        t["score"] = score
        t["score_explanation"] = explanation
        scored.append(t)

    scored.sort(key=lambda x: x["score"], reverse=True)
    return Response({"tasks": scored[:3]})

@api_view(["POST"])
def feedback(request):
    task_id = request.data.get("task_id")
    helpful = request.data.get("helpful")

    if helpful is None:
        return Response({"error": "Missing 'helpful' flag"}, status=400)

    weights, _ = AlgorithmWeights.objects.get_or_create(id=1)

    if bool(helpful):
        weights.urgency_weight += 0.01
        weights.importance_weight += 0.01
    else:
        weights.urgency_weight -= 0.01
        weights.importance_weight -= 0.01

    # Ensure no negative weight
    weights.urgency_weight = max(0.01, weights.urgency_weight)
    weights.importance_weight = max(0.01, weights.importance_weight)

    # Normalize
    total = (
        weights.urgency_weight +
        weights.importance_weight +
        weights.effort_weight +
        weights.dependency_weight
    )
    weights.urgency_weight /= total
    weights.importance_weight /= total
    weights.effort_weight /= total
    weights.dependency_weight /= total

    weights.save()

    return Response({"message": "Feedback saved!"})
