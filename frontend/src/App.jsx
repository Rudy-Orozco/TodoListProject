import React, { useRef } from 'react';
import AddTodoForm from './components/AddTodoForm';
import TodoList from './components/TodoList';

export default function App() {
  const todoListRef = useRef();

  const handleTodoAdded = () => {
    // Call loadTodos in TodoList to refresh the list
    if (todoListRef.current) {
      todoListRef.current.loadTodos();
    }
  };

  return (
    <div>
      <h1>Todo App</h1>
      <AddTodoForm onTodoAdded={handleTodoAdded} />
      <TodoList ref={todoListRef} />
    </div>
  );
}
