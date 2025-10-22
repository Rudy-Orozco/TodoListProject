const API_URL = 'http://127.0.0.1:8000/todos';

export const getTodos = async () => {
  const res = await fetch(API_URL);
  return res.json();
};

export const addTodo = async (todo) => {
  const res = await fetch(API_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(todo),
  });
  return res.json();
};

export const deleteTodo = async (title) => {
  const res = await fetch(`${API_URL}/${title}`, { method: 'DELETE' });
  return res.json();
};

export const searchTodos = async (fragment) => {
  const res = await fetch(`${API_URL}/search/${fragment}`);
  return res.json();
};
