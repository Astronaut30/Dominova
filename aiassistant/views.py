from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .engine import answer
from .models import Query

SUGGESTED_QUESTIONS = [
    "Who has no work today?",
    "Who is overloaded?",
    "Which projects are at risk?",
    "Summarize today's progress",
    "Generate weekly report",
    "Suggest task redistribution",
]


@login_required
def assistant(request):
    if request.method == 'POST':
        question = request.POST.get('question', '').strip()
        if question:
            reply = answer(question)
            Query.objects.create(user=request.user, question=question, answer=reply)
        return redirect('aiassistant:assistant')

    history = request.user.ai_queries.all()[:20]
    return render(request, 'aiassistant/assistant.html', {
        'history': history,
        'suggested': SUGGESTED_QUESTIONS,
    })
