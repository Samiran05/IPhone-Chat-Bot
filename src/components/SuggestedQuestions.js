import React from 'react';

const SuggestedQuestions = ({ onQuestionClick, isLoading }) => {
  const questions = [
    "How to save iPhone battery?",
    "iPhone 15 vs iPhone 14",
    "Fix iPhone not charging",
    "Best iPhone apps 2024"
  ];

  return (
    <div className="mt-3 flex flex-wrap gap-2">
      {questions.map((question, index) => (
        <button
          key={index}
          onClick={() => onQuestionClick(question)}
          className="text-xs bg-white border border-gray-200 hover:bg-gray-50 px-3 py-2 rounded-full transition-colors"
          disabled={isLoading}
        >
          {question}
        </button>
      ))}
    </div>
  );
};

export default SuggestedQuestions;
