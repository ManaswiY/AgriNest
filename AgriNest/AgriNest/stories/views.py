from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Avg
from .models import Story, StoryComment, StoryRating

def story_list(request):
    stories = Story.objects.all().order_by('-created_at')
    return render(request, 'stories/story_list.html', {'stories': stories})

def story_detail(request, pk):
    story = get_object_or_404(Story, pk=pk)
    comments = story.comments.all()
    avg_rating = story.ratings.aggregate(avg=Avg('rating'))['avg']
    return render(request, 'stories/story_detail.html', {
        'story': story,
        'comments': comments,
        'avg_rating': avg_rating
    })

@login_required
def add_comment(request, pk):
    if request.method == 'POST':
        story = get_object_or_404(Story, pk=pk)
        text = request.POST.get('comment')
        if text:
            StoryComment.objects.create(story=story, user=request.user, comment=text)
        # Use namespaced redirect
        return redirect('stories:story_detail', pk=pk)

@login_required
@csrf_exempt
def add_rating(request, pk):
    if request.method == 'POST':
        story = get_object_or_404(Story, pk=pk)
        rating_val = int(request.POST.get('rating', 0))
        if 1 <= rating_val <= 5:
            StoryRating.objects.update_or_create(
                story=story, user=request.user,
                defaults={'rating': rating_val}
            )
        # Use namespaced redirect
        return redirect('stories:story_detail', pk=pk)
