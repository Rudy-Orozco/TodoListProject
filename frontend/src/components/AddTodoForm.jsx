import React, { useState } from 'react';
import { addTodo } from '../services/todoService';

export default function AddTodoForm({ onTodoAdded }) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title) return;

    await addTodo({ title, description });
    setTitle('');
    setDescription('');

    // Call parent callback to reload list
    if (onTodoAdded) onTodoAdded();
  };

  return (
    <form onSubmit={handleSubmit}>
      <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Title" required />
      <input value={description} onChange={e => setDescription(e.target.value)} placeholder="Description" />
      <button type="submit">Add Todo</button>
    </form>
  );
}
