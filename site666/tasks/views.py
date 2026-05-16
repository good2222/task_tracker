from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.utils import timezone
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CommentForm, RegisterForm, TaskForm
from .models import Task


class SignUpView(CreateView):
    form_class = RegisterForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('task_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'Акаунт створено. Можна працювати із завданнями')
        return response


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'
    paginate_by = 8

    def get_queryset(self):
        tasks = Task.objects.select_related('author')
        status = self.request.GET.get('status')
        priority = self.request.GET.get('priority')
        deadline = self.request.GET.get('deadline')

        if status:
            tasks = tasks.filter(status=status)
        if priority:
            tasks = tasks.filter(priority=priority)
        if deadline:
            tasks = tasks.filter(due_date__lte=deadline)

        return tasks

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_tasks = Task.objects.all()
        context['status_choices'] = Task.STATUS_CHOICES
        context['priority_choices'] = Task.PRIORITY_CHOICES
        context['selected_status'] = self.request.GET.get('status', '')
        context['selected_priority'] = self.request.GET.get('priority', '')
        context['selected_deadline'] = self.request.GET.get('deadline', '')
        context['total_tasks'] = all_tasks.count()
        context['done_tasks'] = all_tasks.filter(status=Task.STATUS_DONE).count()
        context['active_tasks'] = all_tasks.exclude(status=Task.STATUS_DONE).count()
        context['late_tasks'] = all_tasks.exclude(status=Task.STATUS_DONE).filter(
            due_date__lt=timezone.localdate(),
        ).count()
        return context


class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = 'tasks/task_detail.html'
    context_object_name = 'task'

    def get_queryset(self):
        return Task.objects.select_related('author').prefetch_related('comments__author')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = self.object
            comment.author = request.user
            comment.save()
            messages.success(request, 'Коментар додано')
            return redirect(self.object)

        context = self.get_context_data(comment_form=form)
        return self.render_to_response(context)


class OwnerOrStaffMixin(UserPassesTestMixin):
    def test_func(self):
        task = self.get_object()
        return task.author == self.request.user or self.request.user.is_staff


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Завдання створено')
        return super().form_valid(form)


class TaskUpdateView(LoginRequiredMixin, OwnerOrStaffMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'

    def form_valid(self, form):
        messages.success(self.request, 'Завдання оновлено')
        return super().form_valid(form)


class TaskDeleteView(LoginRequiredMixin, OwnerOrStaffMixin, DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('task_list')

    def form_valid(self, form):
        messages.success(self.request, 'Завдання видалено')
        return super().form_valid(form)
