from fastapi import FastAPI, status, HTTPException, APIRouter
# from fastapi.responses import HTMLResponse
from enums import submission_enum as sEnum
from services import profile as p
from services import general as g
from services import status as s



app = FastAPI()

v1_router = APIRouter()

tags_metadata = [
    {
        "name": "Root",
        "description": "Status Check"
    },
    {
        "name": "Profile",
        "description": "Profile Information"
    },
    {
        "name": "General",
        "description": "General Information"
    }
]

app = FastAPI(openapi_tags=tags_metadata)

"""

    ROOT

"""

app.include_router(v1_router, prefix="/v1")

@v1_router.get("/", tags=["Root"], status_code=status.HTTP_200_OK)
def root() -> dict[str, str]:

    if not s.health_check():
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="CodeForces API is down")
    
    return {"status": "OK"}


"""

    PROFILE

"""
    


@v1_router.get("/users/{username}", status_code=status.HTTP_200_OK, tags=["Profile"])
def profile(username:str) -> dict[str, str | int]:
    
    response = p.personal_data(username=username)
    
    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    return response



@v1_router.get("/users/{username}/rating", status_code=status.HTTP_200_OK, tags=["Profile"])
def rating(username:str) -> dict[str, str | int | list]:

    response = p.rating_history(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@v1_router.get("/users/{username}/linechart", status_code=status.HTTP_200_OK, tags=["Profile"])
def rating(username:str) -> dict[str, str | int | list]:

    response = p.rating_stats(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response


"""
@v1_router.get("/users/{username}/submissions", status_code=status.HTTP_200_OK, tags=["Profile"])
def submissions(username:str, grouped: bool | None = None ) -> dict:

    if not grouped:
        response = p.submissions(username=username)

        if not response:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

        return response

    response = p.grouped_submissions(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response
"""

@v1_router.get("/users/{username}/submissions", status_code=status.HTTP_200_OK, tags=["Profile"])
def submissions(username: str, start:int | None = None, count:int | None = None,  group_by: sEnum.GroupByOption | None = None):

    if group_by == sEnum.GroupByOption.verdict:
        response = p.verdict_submissions(username=username, start=start, count=count)
    elif group_by == sEnum.GroupByOption.language:
        response = p.language_submissions(username=username, start=start, count=count)
    elif group_by == sEnum.GroupByOption.rating:
        response = p.rating_submissions(username=username, start=start, count=count)
    else:
        response = p.submissions(username=username, start=start, count=count)
        # response = p.unsolved(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response


@v1_router.get("/users/{username}/unsolved", status_code=status.HTTP_200_OK, tags=["Profile"])
def submissions(username: str):

    response = p.unsolved(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@v1_router.get("/users/{username}/unsolved/random", status_code=status.HTTP_200_OK, tags=["Profile"])
def tags(username:str):

    response = p.random_unsolved_problem(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@v1_router.get("/users/{username}/tags", status_code=status.HTTP_200_OK, tags=["Profile"])
def tags(username:str) -> dict[str, int]:

    response = p.submission_tags(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response




"""

    GENERAL

"""


@v1_router.get("/contests", status_code=status.HTTP_200_OK, tags=["General"])
def contests():

    response = g.contests()
    
    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@v1_router.get("/users", status_code=status.HTTP_200_OK, tags=["General"])
def contests():

    response = g.users()
    
    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response

@v1_router.get("/compare", status_code=status.HTTP_200_OK, tags=["General"])
def compare(handles: str):
    
    names = [h.strip() for h in handles.split(",") if h.strip()]

    if len(names) != 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Exact 2 handles!: ?handles=a,b",
        )

    a, b = names
    if a.lower() == b.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Handles must be different!",
        )

    response = g.compare(user1=a, user2=b)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    return response