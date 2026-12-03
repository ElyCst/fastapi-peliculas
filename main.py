import os
from typing import Optional
from fastapi import FastAPI, Body, Path, Query, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Optional
from user_jwt import createToken, validateToken
from fastapi.security import HTTPBearer
from bd.database import Session, engine, Base
from models.movie import Movie as ModelMovie
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title='Aprendiendo FastApi',
    description='Una api en los primeros pasos',
    version='0.0.1'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "https://fastapi-peliculas-4rrv.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

Base.metadata.create_all(bind=engine)

class User(BaseModel):
    email: str
    password: str


class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field( default= 'Titulo de la pelicula',min_length=3, max_length=60)
    overview: str = Field(default='Descripcion de la pelicula', min_length=3, max_length=60)
    year: int = Field(default=2023)
    rating: float = Field(ge=1, le=10)
    category: str = Field(min_length=3, max_length=40, default='Aqui va la categoria')

class BearerJWT(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        data = validateToken(auth.credentials)

        if data.get('email') != os.environ['APP_EMAIL']:
            raise HTTPException(
                status_code=403,
                detail='Credenciales incorrectas'
            )

movies = [
    {
        "id": 1,
        "title": "El Padrino",
        "overview": "El Padrino es una película de 1972 dirigida por Francis Ford Coppola ...",
        "year": 1972,
        "rating": 9.2,
        "category": "Crimen"
    },
    {
        "id": 2,
        "title": "El Caballero Oscuro",
        "overview": "El Caballero Oscuro es una película de superhéroes de 2008 dirigida por Christopher Nolan ...",
        "year": 2008,
        "rating": 9.0,
        "category": "Acción"
    },
    {
        "id": 3,
        "title": "Pulp Fiction",
        "overview": "Pulp Fiction es una película de 1994 dirigida por Quentin Tarantino ...",
        "year": 1994,
        "rating": 8.9,
        "category": "Crimen"
    }
]


@app.post("/login", tags=["authentication"])
def login(user: User):
    if user.email == os.environ["APP_EMAIL"] and user.password == os.environ["APP_PASSWORD"]:
        return JSONResponse(content=createToken({"email": user.email}))

    raise HTTPException(
        status_code=401,
        detail="Correo o contraseña incorrectos"
    )


@app.get('/movies', tags=['Movies'], status_code=200, dependencies=[Depends(BearerJWT())])
def get_movies():
    db = Session()
    try:
        data = db.query(ModelMovie).all()
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()


@app.get('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(BearerJWT())])
def get_movie(id: int = Path(ge=1, le=100)):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Recurso no encontrado'})
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()

@app.get('/movies/', tags=['Movies'], dependencies=[Depends(BearerJWT())])
def get_movies_by_category(category: str = Query(min_length=3, max_length=15)):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.category == category).all()
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()

@app.post('/movies/', tags=["Movies"], status_code=201, dependencies=[Depends(BearerJWT())])
def create_movie(movie: Movie):
    db = Session()
    try:
        newMovie = ModelMovie(**movie.model_dump())
        db.add(newMovie)
        db.commit()
        db.refresh(newMovie)
        return JSONResponse(status_code=201, content={
            'message': 'Se ha cargado una nueva pelicula',
            'movie': jsonable_encoder(newMovie)
        })
    finally:
        db.close()


@app.put('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(BearerJWT())])
def update_movie(id: int, movie: Movie):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Recurso no encontrado'})
        data.title = movie.title
        data.overview = movie.overview
        data.year = movie.year
        data.rating = movie.rating
        data.category = movie.category
        db.commit()
        db.refresh(data)
        return JSONResponse(status_code=200, content={
            'message': 'Se ha modificado la pelicula',
            'movie': jsonable_encoder(data)
        })
    finally:
        db.close()

@app.delete('/movies/{id}', tags=['Movies'], status_code=200, dependencies=[Depends(BearerJWT())])
def delete_movie(id: int):
    db = Session()
    try:
        data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Recurso no encontrado'})
        db.delete(data)
        db.commit()
        return JSONResponse(status_code=200, content={'message': 'Se ha eliminado una pelicula'})
    finally:
        db.close()


app.mount(
    "/",
    StaticFiles(directory=os.path.join(os.path.dirname(__file__), "frontend"), html=True),
    name="frontend",
)
