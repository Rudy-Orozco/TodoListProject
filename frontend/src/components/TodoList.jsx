import React, { useEffect, useState, forwardRef, useImperativeHandle } from 'react';
import { getTodos, deleteTodo, searchTodos } from '../services/todoService';

const TodoList = forwardRef((props, ref) => {
  const [todos, setTodos] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');

  const loadTodos = async () => {
    const data = await getTodos();
    setTodos(data);
  };

  useImperativeHandle(ref, () => ({
    loadTodos
  }));

  useEffect(() => {
    loadTodos();
  }, []);

  const handleDelete = async (title) => {
    await deleteTodo(title);
    loadTodos();
  };

  const handleSearch = async () => {
    if (!searchTerm) return loadTodos();
    const results = await searchTodos(searchTerm);
    setTodos(results);
  };

  return (
    <div>
      <input value={searchTerm} onChange={e => setSearchTerm(e.target.value)} placeholder="Search todos" />
      <button onClick={handleSearch}>Search</button>
      <button onClick={loadTodos}>Reset</button>

      <ul>
        {todos.map(todo => (
          <li key={todo.id}>
            <strong>{todo.title}</strong> - {todo.description}
            <button onClick={() => handleDelete(todo.title)}>Delete</button>
          </li>
        ))}
      </ul>
    </div>
  );
});

export default TodoList;
