from fastapi import FastAPI, status, HTTPException
# from fastapi.responses import HTMLResponse
from services import profile as p
from services import general as g
from services import status as s



app = FastAPI()

tags_metadata = [
    {
        "name": "Root",
        "description": "Status Check"
    },
    {
        "name": "Profile",
        "description": "Profile Information"
    }
]

app = FastAPI(openapi_tags=tags_metadata)


@app.get("/", tags=["Root"], status_code=status.HTTP_200_OK)
def root() -> dict[str, str]:

    if not s.health_check():
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="CodeForces API is down")
    
    return {"status": "OK"}



@app.get("/profile/{username}", status_code=status.HTTP_200_OK, tags=["Profile"])
def profile(username:str) -> dict[str, str | int]:
    
    response = p.personal_data(username=username)
    
    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    return response



@app.get("/rating/{username}", status_code=status.HTTP_200_OK, tags=["Profile"])
def rating(username:str) -> dict[str, str | int | list]:

    response = p.rating_history(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@app.get("/stats/{username}", status_code=status.HTTP_200_OK, tags=["Profile"])
def rating(username:str) -> dict[str, str | int | list]:

    response = p.rating_stats(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@app.get("/submissions/{username}", status_code=status.HTTP_200_OK, tags=["Profile"])
def submissions(username:str) -> dict:

    response = p.submissions(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@app.get("/tags/{username}", status_code=status.HTTP_200_OK, tags=["Profile"])
def tags(username:str) -> dict[str, int]:

    response = p.submission_tags(username=username)

    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@app.get("/contests", status_code=status.HTTP_200_OK, tags=["General"])
def contests():

    response = g.contests()
    
    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response



@app.get("/users", status_code=status.HTTP_200_OK, tags=["General"])
def contests():

    response = g.users()
    
    if not response:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return response