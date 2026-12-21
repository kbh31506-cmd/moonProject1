from django.shortcuts import render, redirect
from django.db import connection
from django.core.files.storage import FileSystemStorage

# Create your views here.

def _fetch_all(sql, params=None):
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

def _fetch_one(sql, params=None):
    rows = _fetch_all(sql, params)
    return rows[0] if rows else None

def main(request):
    return render(request, 'moonhtml/main.html')

def list_members(request):
    members = _fetch_all(
        "SELECT id, username, phone, email, category, profile_image, status, created_at, updated_at, bio "
        "FROM members ORDER BY id DESC"
    )
    return render(request, "moonhtml/list.html", {"members": members})

def create_form(request):
    return render(request, "moonhtml/create.html")

def create(request):
    if request.method == "POST":
        username = request.POST.get("username")
        phone = request.POST.get("phone") or None
        email = request.POST.get("email")
        category = request.POST.get("category") or None
        profile_image = request.FILES.get('profile_image')
        image_url = None
        status = request.POST.get("status") or None
        bio = request.POST.get("bio")
            
        if profile_image:
            fs = FileSystemStorage()
            filename = fs.save(profile_image.name, profile_image)
            image_url = fs.url(filename)

        sql = """
            INSERT INTO members (username, phone, email, category, profile_image, status, bio)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        with connection.cursor() as cursor:
            cursor.execute(sql, [username, phone, email, category, image_url, status, bio])

    return redirect("moons:list")

def delete(request, member_id):
    if request.method == "POST":
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM members WHERE id = %s", [member_id])

    return redirect("moons:list")

# 수정 폼 출력 전용 함수
def update_form(request, member_id):
    member = _fetch_one(
        "SELECT id, username, phone, email, category, profile_image, status, created_at, updated_at, bio "
        "FROM members WHERE id = %s",
        [member_id],
    )
    if member is None:
        return redirect("moons:list")
    
    return render(request, "moonhtml/update.html", {"member": member})

# 수정 처리 전용 함수 (UPDATE 쿼리 적용)
def update(request, member_id):
    if request.method == "POST":
        # 기존 회원 정보 가져오기 (새 이미지를 업로드하지 않았을 때 기존 이미지 유지 목적)
        member = _fetch_one("SELECT profile_image FROM members WHERE id = %s", [member_id])
        if member is None:
            return redirect("moons:list")

        username = request.POST.get("username")
        phone = request.POST.get("phone") or None
        email = request.POST.get("email")
        category = request.POST.get("category") or None
        profile_image = request.FILES.get('profile_image')
        status = request.POST.get("status") or None
        bio = request.POST.get("bio")
        
        # 새 이미지가 첨부되면 저장하고, 안 들어오면 기존 이미지 유지
        if profile_image:
            fs = FileSystemStorage()
            filename = fs.save(profile_image.name, profile_image)
            image_url = fs.url(filename)
        else:
            image_url = member['profile_image']

        # UPDATE 구문으로 변경 (%s 8개와 파라미터 8개 일치)
        sql = """
            UPDATE members 
            SET username = %s, phone = %s, email = %s, category = %s, 
                profile_image = %s, status = %s, bio = %s
            WHERE id = %s
        """
        with connection.cursor() as cursor:
            cursor.execute(sql, [username, phone, email, category, image_url, status, bio, member_id])
        
    return redirect("moons:list")

def detail(request, member_id):
    member = _fetch_one(
        "SELECT id, username, phone, email, category, profile_image, status, bio , created_at, updated_at "
        "FROM members WHERE id = %s",
        [member_id],
    )
    if member is None:
        return redirect("moons:list")
    return render(request, "moonhtml/detail.html", {"member": member})

def statis(request):
    # 1. 전체 회원/접수 목록 데이터 조회
    members = _fetch_all(
        "SELECT id, username, phone, email, category, profile_image, status, created_at, updated_at, bio "
        "FROM members ORDER BY id DESC"
    )
    # 2. 상태 문자열 대조 및 카운트 계산
    total_count = len(members)
    pending_count = 0  # 처리중
    completed_count = 0  # 처리 완료

    for member in members:
        # dict 또는 객체 형태에 맞게 status 값 추출 (기본값 '')
        status_val = (
            member.get("status", "")
            if isinstance(member, dict)
            else getattr(member, "status", "")
        )
        if status_val:
            status_str = str(status_val).strip()
            if "처리완료" in status_str:
                completed_count += 1
            elif "처리중" in status_str:
                pending_count += 1
    context = {
        "total_count": total_count,
        "pending_count": pending_count,
        "completed_count": completed_count,
    }
    return render(request, "moonhtml/statis.html", context)