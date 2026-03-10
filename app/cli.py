import typer

app = typer.Typer(help='web-watch-api CLI')


@app.command()
def hello():
    print('web-watch-api CLI ready')


if __name__ == '__main__':
    app()
