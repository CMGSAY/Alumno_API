
from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Field, create_engine, Session, select
from typing import Optional

app = FastAPI()

# -------------------- MODELOS --------------------

class Alumno(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    apellido: str
    edad: int
    genero: str
    correo: str
    telefono: str


class Curso(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    descripcion: str
    activo: bool = True


class Asignacion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    alumno_id: int = Field(foreign_key="alumno.id")
    curso_id: int = Field(foreign_key="curso.id")
    comentario: Optional[str] = None
    activo: bool = True


# -------------------- BASE DE DATOS --------------------

engine = create_engine("sqlite:///alumnos.db")

def create_db():
    SQLModel.metadata.create_all(engine)

@app.on_event("startup")
def on_startup():
    create_db()


# -------------------- ALUMNOS --------------------

@app.post("/alumnos/")
def crear_alumno(alumno: Alumno):
    with Session(engine) as session:
        session.add(alumno)
        session.commit()
        session.refresh(alumno)
        return alumno


@app.get("/alumnos/")
def listar_alumnos():
    with Session(engine) as session:
        return session.exec(select(Alumno)).all()


@app.get("/alumnos/{alumno_id}")
def obtener_alumno(alumno_id: int):
    with Session(engine) as session:
        alumno = session.get(Alumno, alumno_id)
        if not alumno:
            raise HTTPException(status_code=404, detail="Alumno no encontrado")
        return alumno


@app.put("/alumnos/{alumno_id}")
def actualizar_alumno(alumno_id: int, datos: Alumno):
    with Session(engine) as session:
        alumno_db = session.get(Alumno, alumno_id)
        if not alumno_db:
            raise HTTPException(status_code=404, detail="Alumno no encontrado")

        alumno_db.nombre = datos.nombre
        alumno_db.apellido = datos.apellido
        alumno_db.edad = datos.edad
        alumno_db.genero = datos.genero
        alumno_db.correo = datos.correo
        alumno_db.telefono = datos.telefono

        session.commit()
        session.refresh(alumno_db)
        return alumno_db


@app.delete("/alumnos/{alumno_id}")
def eliminar_alumno(alumno_id: int):
    with Session(engine) as session:
        alumno = session.get(Alumno, alumno_id)
        if not alumno:
            raise HTTPException(status_code=404, detail="Alumno no encontrado")

        session.delete(alumno)
        session.commit()
        return {"mensaje": "Alumno eliminado"}


# -------------------- CURSOS --------------------

@app.post("/cursos/")
def crear_curso(curso: Curso):
    with Session(engine) as session:
        session.add(curso)
        session.commit()
        session.refresh(curso)
        return curso


@app.get("/cursos/")
def listar_cursos():
    with Session(engine) as session:
        return session.exec(select(Curso)).all()


@app.get("/cursos/{curso_id}")
def obtener_curso(curso_id: int):
    with Session(engine) as session:
        curso = session.get(Curso, curso_id)
        if not curso:
            raise HTTPException(status_code=404, detail="Curso no encontrado")
        return curso


@app.put("/cursos/{curso_id}")
def actualizar_curso(curso_id: int, datos: Curso):
    with Session(engine) as session:
        curso_db = session.get(Curso, curso_id)
        if not curso_db:
            raise HTTPException(status_code=404, detail="Curso no encontrado")

        curso_db.nombre = datos.nombre
        curso_db.descripcion = datos.descripcion
        curso_db.activo = datos.activo

        session.commit()
        session.refresh(curso_db)
        return curso_db


@app.delete("/cursos/{curso_id}")
def eliminar_curso(curso_id: int):
    with Session(engine) as session:
        curso = session.get(Curso, curso_id)
        if not curso:
            raise HTTPException(status_code=404, detail="Curso no encontrado")

        session.delete(curso)
        session.commit()
        return {"mensaje": "Curso eliminado"}


# -------------------- ASIGNACIONES --------------------

@app.post("/asignaciones/")
def crear_asignacion(asignacion: Asignacion):
    with Session(engine) as session:
        # validar existencia
        alumno = session.get(Alumno, asignacion.alumno_id)
        curso = session.get(Curso, asignacion.curso_id)

        if not alumno or not curso:
            raise HTTPException(status_code=400, detail="Alumno o Curso no existe")

        session.add(asignacion)
        session.commit()
        session.refresh(asignacion)
        return asignacion


@app.get("/asignaciones/")
def listar_asignaciones():
    with Session(engine) as session:
        return session.exec(select(Asignacion)).all()


@app.get("/asignaciones/{asignacion_id}")
def obtener_asignacion(asignacion_id: int):
    with Session(engine) as session:
        asignacion = session.get(Asignacion, asignacion_id)
        if not asignacion:
            raise HTTPException(status_code=404, detail="Asignación no encontrada")
        return asignacion


@app.put("/asignaciones/{asignacion_id}")
def actualizar_asignacion(asignacion_id: int, datos: Asignacion):
    with Session(engine) as session:
        asignacion_db = session.get(Asignacion, asignacion_id)
        if not asignacion_db:
            raise HTTPException(status_code=404, detail="Asignación no encontrada")

        asignacion_db.alumno_id = datos.alumno_id
        asignacion_db.curso_id = datos.curso_id
        asignacion_db.comentario = datos.comentario
        asignacion_db.activo = datos.activo

        session.commit()
        session.refresh(asignacion_db)
        return asignacion_db


@app.delete("/asignaciones/{asignacion_id}")
def eliminar_asignacion(asignacion_id: int):
    with Session(engine) as session:
        asignacion = session.get(Asignacion, asignacion_id)
        if not asignacion:
            raise HTTPException(status_code=404, detail="Asignación no encontrada")

        session.delete(asignacion)
        session.commit()
        return {"mensaje": "Asignación eliminada"}