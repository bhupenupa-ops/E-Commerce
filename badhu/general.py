from .models import Category
def categories(request):
   data={ 'categories': Category.objects.all() }
  
   return data