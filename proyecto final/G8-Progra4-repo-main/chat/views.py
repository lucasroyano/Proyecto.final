from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Room

@login_required
def index(request):
    rooms = Room.objects.all()
    return render(request, 'chat/index.html', {'rooms': rooms})

@login_required
def room(request, room_name):
    room = Room.objects.get(slug=room_name)
    messages = room.messages.all()
    return render(request, 'chat/room.html', {
        'room_name': room_name,
        'room': room,
        'messages': messages
    })
