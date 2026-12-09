import pytest


@pytest.mark.asyncio
async def test_create_project(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = await client.post("/api/v1/projects", json={
        "name": "Test Project",
        "description": "Desc",
        "owner_id": 1
    }, headers=headers)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Project"


@pytest.mark.asyncio
async def test_create_task(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Сначала создаем проект
    await client.post("/api/v1/projects", json={"name": "P1", "owner_id": 1}, headers=headers)

    # Создаем задачу в проекте 1
    response = await client.post("/api/v1/projects/1/tasks", json={
        "title": "Test Task",
        "description": "Task Desc"
    }, headers=headers)
    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"
    assert response.json()["status"] == "todo"


@pytest.mark.asyncio
async def test_get_tasks_pagination(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = await client.get("/api/v1/tasks?page=1&size=5", headers=headers)
    assert response.status_code == 200
    assert "items" in response.json()
    assert "total" in response.json()


@pytest.mark.asyncio
async def test_unauthorized_access(client):
    # Пробуем получить задачи без токена
    response = await client.get("/api/v1/tasks")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_task_not_found(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    response = await client.get("/api/v1/tasks/9999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_validation_error(client, auth_token):
    headers = {"Authorization": f"Bearer {auth_token}"}
    # Создаем проект
    await client.post("/api/v1/projects", json={"name": "P1", "owner_id": 1}, headers=headers)

    # Отправляем задачу без обязательного поля title
    response = await client.post("/api/v1/projects/1/tasks", json={
        "description": "No title here"
    }, headers=headers)
