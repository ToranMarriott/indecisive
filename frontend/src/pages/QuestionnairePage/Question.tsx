interface QuestionProps {
  title: string;
  description: string;
  options: string[];
  placeholder: string;
  name: "categories" | "areas";
  selectedAnswers: string[];
  onChange: (event: React.ChangeEvent<HTMLSelectElement>) => void;
  onRemove: (name: "categories" | "areas", answer: string) => void;
}

export default function Question({
  title,
  description,
  options,
  placeholder,
  name,
  selectedAnswers,
  onChange,
  onRemove,
}: QuestionProps) {
  return (
    <fieldset className="questionnaire-fieldset">
      <legend className="questionnaire-question">{title}</legend>

      <p className="questionnaire-description">{description}</p>

      <select
        name={name}
        className="questionnaire-dropdown"
        aria-label={placeholder}
        value=""
        onChange={onChange}
      >
        <option value="" disabled>
          {placeholder}
        </option>

        {options.map((option) => {
          return (
            <option key={`${name}-${option}`} value={option}>
              {option}
            </option>
          );
        })}
      </select>
      <div className="questionnaire-selected-options">
        {selectedAnswers.map((answer) => {
          return (
            <button
              onClick={() => onRemove(name, answer)}
              key={answer}
              className="questionnaire-pills"
              type="button"
              aria-label={`Remove ${answer}`}
            >
              {answer}
              <span aria-hidden="true">×</span>
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}
