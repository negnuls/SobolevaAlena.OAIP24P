from flask import Flask, render_template
app = Flask(__name__)
movies = [
    {
        "id": 1,
        "title": "Интерстеллар",
        "year": 2014,
        "rating": 8.7,
        "genre": "фантастика",
        "description": "группа исследователей отправляется в космос, чтобы найти новый дом для человечества."
    },
    {
        "id": 2,
        "title": "Матрица",
        "year": 1999,
        "rating": 8.5,
        "genre": "фантастика, боевик",
        "description": "программист узнаёт, что привычный ему мир является искусственной реальностью."
    },
    {
        "id": 3,
        "title": "Рапунцель: Запутанная история",
        "year": 2010,
        "rating": 8.1,
        "genre": "мультфильм, комедия",
        "description": "юная принцесса с волшебными длинными волосами сбегает из башни, чтобы увидеть мир и раскрыть тайну своего прошлого."
    },
    {
        "id": 4,
        "title": "Остров проклятых",
        "year": 2010,
        "rating": 8.2,
        "genre": "триллер, детектив",
        "description": "два федеральных маршала расследуют исчезновение пациентки из психиатрической больницы на отдалённом острове."
    },
    {
        "id": 5,
        "title": "Бойцовский клуб",
        "year": 1999,
        "rating": 7.7,
        "genre": "драма, триллер",
        "description": "офисный служащий, уставший от рутины, знакомится с харизматичным торговцем мылом и вместе с ним основывает подпольный бойцовский клуб."
    }
]

@app.route("/")
def index():
    return render_template("index.html", movies=movies)

@app.route("/movie/<int:movie_id>")
def movie(movie_id):

    for movie in movies:
        if movie["id"] == movie_id:
            return render_template("movie.html", movie=movie)
    return "Фильм не найден", 404

if __name__ == "__main__":
    app.run(debug=True)