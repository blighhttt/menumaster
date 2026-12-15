import json
import re
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from .generator import ANIMAL_WORDS, VENUE_CATEGORIES, generate_items, generate_with_gemini, validate_constraints
from .models import SavedMenu

def _payload(request): return json.loads(request.body or "{}")
def _filters(data):
    value=data.get("filters",[]); return value if isinstance(value,list) else [value]
def _prompt_understood(text):
    if not text: return True
    text=text.lower()
    return bool(re.search(r"[а-яё]{3,}",text)) and not any(x in text for x in ("бетон","кирпич","пластик","стекло","яд"))
def _replacement_warning(prompt, filters):
    text=prompt.lower(); selected=" ".join(filters).lower()
    if ("вегетариан" in selected or "веган" in selected) and any(word in text for word in ANIMAL_WORDS):
        return "Мясной или рыбный компонент заменён растительной альтернативой, чтобы соблюсти выбранные фильтры."
    return None
def _analytics(item):
    cost=sum(int(row.get("purchase_price",0)) for row in item.get("ingredients",[])); price=max(1,int(item.get("price",1)))
    item["food_cost"]=cost; item["margin"]=round((price-cost)/price*100,1)
    item["analytics"]={"food_cost":cost,"margin":item["margin"],"profit":price-cost,"tags":item.get("tags",[])}
    return item

@ensure_csrf_cookie
def home(request):
    initial=[]
    if request.user.is_authenticated:
        initial=[dict(row.details,id=row.id,name=row.name,description=row.description,price=row.price,nutrition=row.nutrition,social_post=row.social_post,category=row.category) for row in request.user.saved_menu_items.all()]
    return render(request,"menu_ai/home.html",{
        "initial_menu_json":json.dumps(initial,ensure_ascii=False),
        "venue_categories_json":json.dumps(VENUE_CATEGORIES,ensure_ascii=False),
    })

@require_POST
def generate(request):
    try:
        data=_payload(request); venue=data.get("venue",""); category=data.get("category","Основные блюда")
        if category not in VENUE_CATEGORIES.get(venue,[]): return JsonResponse({"error":"Выберите категорию, подходящую формату заведения."},status=400)
        data["prompt"]=str(data.get("prompt","")).strip()[:600]
        filters=_filters(data)
        warning=None if _prompt_understood(data["prompt"]) else "Не получилось понять пожелание, вот идеи по выбранным параметрам"
        if warning: data["prompt"]=""
        warning=warning or _replacement_warning(data["prompt"],filters)
        items=None; used_ai=False
        if settings.LLM_API_KEY:
            try: items=generate_with_gemini(data,settings.LLM_API_KEY,settings.LLM_MODEL); used_ai=True
            except Exception: pass
        if not items:
            items=generate_items(category,min(5,max(1,int(data.get("count",3)))),data.get("season",""),data.get("vibe",""),venue,data["prompt"],data.get("inspiration") in (True,"true","1"),filters,data.get("margin",70),data.get("budget"),data.get("exclude",[]))
        validate_constraints(items,data["prompt"],filters)
        return JsonResponse({"items":[_analytics(item) for item in items],"warning":warning,"source":"ai" if used_ai else "fallback"})
    except (ValueError,TypeError,KeyError,json.JSONDecodeError): return JsonResponse({"error":"Проверьте параметры генерации."},status=400)

@require_POST
def generate_set(request):
    try:
        data=_payload(request); categories=VENUE_CATEGORIES.get(data.get("venue",""),[])
        if not categories: return JsonResponse({"error":"Выберите формат заведения."},status=400)
        items=[]
        for category in categories[:4]: items+=generate_items(category,1,data.get("season",""),data.get("vibe",""),data.get("venue",""),str(data.get("prompt",""))[:600],False,_filters(data),data.get("margin",70),data.get("budget"),data.get("exclude",[]))
        return JsonResponse({"items":[_analytics(item) for item in items]})
    except (ValueError,TypeError,json.JSONDecodeError): return JsonResponse({"error":"Не удалось собрать сет меню."},status=400)

@require_POST
def save_item(request):
    if not request.user.is_authenticated: return JsonResponse({"error":"Войдите, чтобы сохранить позицию."},status=401)
    try:
        data=_payload(request); row=SavedMenu.objects.create(user=request.user,name=data["name"],description=data["description"],price=int(data["price"]),nutrition=data.get("nutrition",""),social_post=data.get("social_post",""),category=data.get("category",""),details=data,position=request.user.saved_menu_items.count())
        return JsonResponse({"ok":True,"id":row.id})
    except (KeyError,TypeError,ValueError,json.JSONDecodeError): return JsonResponse({"error":"Не удалось сохранить позицию."},status=400)

@require_POST
def menu_sync(request):
    if not request.user.is_authenticated: return JsonResponse({"ok":True})
    try:
        items=_payload(request).get("items",[]); request.user.saved_menu_items.all().delete()
        for position,data in enumerate(items): SavedMenu.objects.create(user=request.user,name=data["name"],description=data.get("description",""),price=int(data["price"]),nutrition=data.get("nutrition",""),social_post=data.get("social_post",""),category=data.get("category",""),details=data,position=position)
        return JsonResponse({"ok":True})
    except (KeyError,TypeError,ValueError,json.JSONDecodeError): return JsonResponse({"error":"Не удалось синхронизировать меню."},status=400)

def register(request):
    form=UserCreationForm(request.POST or None)
    if request.method=="POST" and form.is_valid(): user=form.save(); login(request,user); messages.success(request,"Аккаунт создан."); return redirect("home")
    return render(request,"menu_ai/auth.html",{"form":form,"title":"Создать аккаунт","submit":"Зарегистрироваться"})
def login_view(request):
    form=AuthenticationForm(request,data=request.POST or None)
    if request.method=="POST" and form.is_valid():
        user=authenticate(request,username=form.cleaned_data["username"],password=form.cleaned_data["password"])
        if user: login(request,user); return redirect(request.GET.get("next") or "home")
    return render(request,"menu_ai/auth.html",{"form":form,"title":"С возвращением","submit":"Войти","is_login":True})
def logout_view(request):
    if request.method=="POST": logout(request)
    return redirect("home")
@login_required
def my_menu(request): return render(request,"menu_ai/my_menu.html",{"items":request.user.saved_menu_items.all()})
@login_required
@require_POST
def delete_item(request,item_id): get_object_or_404(SavedMenu,id=item_id,user=request.user).delete(); return redirect("my_menu")
