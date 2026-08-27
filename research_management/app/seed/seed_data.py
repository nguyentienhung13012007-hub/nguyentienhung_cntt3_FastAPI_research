from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.models.research_task import ResearchTask

from passlib.context import CryptContext


# =====================================================
# PASSWORD HASH
# =====================================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# =====================================================
# HASH PASSWORD
# =====================================================

def hash_password(password: str) -> str:
    """
    Hash password bằng bcrypt.
    Bcrypt chỉ hỗ trợ tối đa 72 bytes.
    """
    password = password[:72]

    return pwd_context.hash(password)


# =====================================================
# SEED DATA
# =====================================================

def seed_data():

    db: Session = SessionLocal()

    try:

        print("=" * 60)
        print("START SEED DATA")
        print("=" * 60)

        # =================================================
        # 1. USERS
        # =================================================

        users_data = [
            {
                "email": "owner01@gmail.com",
                "password": "123456",
                "full_name": "Owner 01"
            },
            {
                "email": "member01@gmail.com",
                "password": "123456",
                "full_name": "Member 01"
            },
            {
                "email": "member02@gmail.com",
                "password": "123456",
                "full_name": "Member 02"
            },
            {
                "email": "member03@gmail.com",
                "password": "123456",
                "full_name": "Member 03"
            },
            {
                "email": "outsider@gmail.com",
                "password": "123456",
                "full_name": "Outsider"
            }
        ]

        users = {}

        for data in users_data:

            user = db.query(User).filter(
                User.email == data["email"]
            ).first()

            if user is None:

                user = User(
                    email=data["email"],
                    password_hash=hash_password(
                        data["password"]
                    ),
                    full_name=data["full_name"],
                    role="USER",
                    is_active=True
                )

                db.add(user)
                db.flush()

                print(
                    f"Created user: {data['email']}"
                )

            else:

                print(
                    f"User already exists: {data['email']}"
                )

            users[data["email"]] = user


        # =================================================
        # 2. RESEARCH PROJECT 1
        # =================================================

        owner = users["owner01@gmail.com"]

        project1 = db.query(
            ResearchProject
        ).filter(
            ResearchProject.name == "AI Research Project"
        ).first()

        if project1 is None:

            project1 = ResearchProject(
                name="AI Research Project",
                description="Nghiên cứu ứng dụng AI",
                owner_id=owner.id
            )

            db.add(project1)
            db.flush()

            print(
                "Created project: AI Research Project"
            )

        else:

            print(
                "Project already exists: AI Research Project"
            )


        # =================================================
        # 3. RESEARCH PROJECT 2
        # =================================================

        project2 = db.query(
            ResearchProject
        ).filter(
            ResearchProject.name == "IoT Research Project"
        ).first()

        if project2 is None:

            project2 = ResearchProject(
                name="IoT Research Project",
                description="Nghiên cứu hệ thống IoT",
                owner_id=owner.id
            )

            db.add(project2)
            db.flush()

            print(
                "Created project: IoT Research Project"
            )

        else:

            print(
                "Project already exists: IoT Research Project"
            )


        # =================================================
        # 4. MEMBERS PROJECT 1
        # =================================================

        project1_members = [
            (
                "owner01@gmail.com",
                "OWNER"
            ),
            (
                "member01@gmail.com",
                "MEMBER"
            ),
            (
                "member02@gmail.com",
                "MEMBER"
            )
        ]

        for email, role in project1_members:

            user = users[email]

            member = db.query(
                ResearchMember
            ).filter(
                ResearchMember.project_id == project1.id,
                ResearchMember.user_id == user.id
            ).first()

            if member is None:

                member = ResearchMember(
                    project_id=project1.id,
                    user_id=user.id,
                    role=role
                )

                db.add(member)

                print(
                    f"Added {email} to Project 1 as {role}"
                )


        # =================================================
        # 5. MEMBERS PROJECT 2
        # =================================================

        project2_members = [
            (
                "owner01@gmail.com",
                "OWNER"
            ),
            (
                "member03@gmail.com",
                "MEMBER"
            )
        ]

        for email, role in project2_members:

            user = users[email]

            member = db.query(
                ResearchMember
            ).filter(
                ResearchMember.project_id == project2.id,
                ResearchMember.user_id == user.id
            ).first()

            if member is None:

                member = ResearchMember(
                    project_id=project2.id,
                    user_id=user.id,
                    role=role
                )

                db.add(member)

                print(
                    f"Added {email} to Project 2 as {role}"
                )


        # =================================================
        # 6. TASK PROJECT 1
        # =================================================

        member1 = users["member01@gmail.com"]
        member2 = users["member02@gmail.com"]

        tasks = [

            ResearchTask(
                project_id=project1.id,
                title="Nghiên cứu mô hình AI",
                description="Tìm hiểu các mô hình AI hiện nay",
                assignee_id=member1.id,
                status="TODO",
                priority="HIGH"
            ),

            ResearchTask(
                project_id=project1.id,
                title="Thu thập dữ liệu",
                description="Thu thập dữ liệu phục vụ nghiên cứu",
                assignee_id=member2.id,
                status="IN_PROGRESS",
                priority="MEDIUM"
            ),

            ResearchTask(
                project_id=project1.id,
                title="Phân tích dữ liệu",
                description="Phân tích dữ liệu thu thập được",
                assignee_id=member1.id,
                status="DONE",
                priority="LOW"
            ),

            ResearchTask(
                project_id=project1.id,
                title="Viết báo cáo nghiên cứu",
                description="Hoàn thiện báo cáo nghiên cứu",
                assignee_id=member2.id,
                status="TODO",
                priority="HIGH"
            )
        ]

        # Chỉ tạo nếu project chưa có task
        existing_task = db.query(
            ResearchTask
        ).filter(
            ResearchTask.project_id == project1.id
        ).first()

        if existing_task is None:

            db.add_all(tasks)

            print(
                "Created sample tasks for Project 1"
            )

        else:

            print(
                "Tasks already exist for Project 1"
            )


        # =================================================
        # 7. TASK PROJECT 2
        # =================================================

        member3 = users["member03@gmail.com"]

        existing_task2 = db.query(
            ResearchTask
        ).filter(
            ResearchTask.project_id == project2.id
        ).first()

        if existing_task2 is None:

            task2 = ResearchTask(
                project_id=project2.id,
                title="Nghiên cứu cảm biến IoT",
                description="Tìm hiểu cảm biến cho hệ thống IoT",
                assignee_id=member3.id,
                status="TODO",
                priority="HIGH"
            )

            db.add(task2)

            print(
                "Created sample task for Project 2"
            )

        else:

            print(
                "Tasks already exist for Project 2"
            )


        # =================================================
        # 8. COMMIT
        # =================================================

        db.commit()

        print()
        print("=" * 60)
        print("SEED DATA SUCCESS")
        print("=" * 60)

        print()
        print("TEST ACCOUNTS:")
        print()

        print(
            "OWNER:"
        )
        print(
            "  email: owner01@gmail.com"
        )
        print(
            "  password: 123456"
        )

        print()

        print(
            "MEMBER 1:"
        )
        print(
            "  email: member01@gmail.com"
        )
        print(
            "  password: 123456"
        )

        print()

        print(
            "MEMBER 2:"
        )
        print(
            "  email: member02@gmail.com"
        )
        print(
            "  password: 123456"
        )

        print()

        print(
            "MEMBER 3:"
        )
        print(
            "  email: member03@gmail.com"
        )
        print(
            "  password: 123456"
        )

        print()

        print(
            "OUTSIDER:"
        )
        print(
            "  email: outsider@gmail.com"
        )
        print(
            "  password: 123456"
        )

        print()
        print("=" * 60)

    except Exception as e:

        db.rollback()

        print()
        print("=" * 60)
        print("SEED DATA FAILED")
        print("=" * 60)

        print(e)

        raise

    finally:

        db.close()


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":
    seed_data()