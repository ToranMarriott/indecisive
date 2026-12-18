import { useState } from "react";
import { categories, areas } from "./questionnaireData";
import { Link, useNavigate, useLocation } from "react-router";
import "./QuestionnairePage.css";
import Question from "./Question";
import type { QuestionnaireAnswers } from "../../types/questionnaire";
import {
  HouseIcon,
  ForkKnifeIcon,
  ShuffleIcon,
  ArrowRightIcon,
  ArrowLeftIcon,
} from "@phosphor-icons/react";

export default function QuestionnairePage() {
  const location = useLocation();

  const previousAnswers: QuestionnaireAnswers | null = location.state;

  const [formData, setFormData] = useState<QuestionnaireAnswers>(
    previousAnswers ?? {
      categories: [],
      areas: [],
    },
  );

  const [currentQuestion, setCurrentQuestion] = useState<number>(0);

  const navigate = useNavigate();

  const totalQuestions = 2;

  const handleSelectChange = (event: React.ChangeEvent<HTMLSelectElement>) => {
    const name = event.target.name;
    const value = event.target.value;

    if (name !== "categories" && name !== "areas") {
      return;
    }
    if (value === "") {
      return;
    }

    setFormData((prevFormData) => {
      if (prevFormData[name].includes(value)) {
        return prevFormData;
      }
      return {
        ...prevFormData,
        [name]: [...prevFormData[name], value],
      };
    });
  };

  const handleRemoval = (name: "categories" | "areas", value: string) => {
    setFormData((prevFormData) => {
      return {
        ...prevFormData,
        [name]: prevFormData[name].filter((answer) => answer !== value),
      };
    });
  };

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (formData.categories.length === 0 && formData.areas.length === 0) {
      return;
    }

    navigate("/recommendations", { state: formData });
  };

  const handleBack = () => {
    setCurrentQuestion((prevCurrentQuestion) => prevCurrentQuestion - 1);
  };

  const handleNext = () => {
    setCurrentQuestion((prevCurrentQuestion) => prevCurrentQuestion + 1);
  };

  const progressIndicator = ((currentQuestion + 1) / totalQuestions) * 100;

  return (
    <div className="questionnaire-wrapper">
      <h1 className="questionnaire-heading">Let's find your next meal.</h1>

      <p className="questionnaire-subtitle">
        A few quick questions to help us find something you'll love.
      </p>

      <div className="questionnaire-eating-preference">
        <button className="questionnaire-eating-in">
          {" "}
          <HouseIcon size={20} aria-hidden="true" />
          Eating In
        </button>
        <button className="questionnaire-eating-out">
          <ForkKnifeIcon size={20} aria-hidden="true" /> Eating Out.
        </button>
      </div>

      <form onSubmit={handleSubmit} className="questionnaire-form">
        <div className="progress-container">
          <p className="questionnaire-progress-label">
            Question {currentQuestion + 1} of {totalQuestions}
          </p>
          <div
            className="progress-track"
            role="progressbar"
            aria-label="Questionnaire progress"
            aria-valuenow={progressIndicator}
            aria-valuemin={0}
            aria-valuemax={100}
          >
            <div
              className="progress-fill"
              style={{ width: `${progressIndicator}%` }}
            ></div>
          </div>
        </div>

        {currentQuestion === 0 && (
          <Question
            title="What type of food do you fancy?"
            description="Select as many options as you like"
            placeholder="Select food categories"
            name="categories"
            options={categories}
            selectedAnswers={formData.categories}
            onChange={handleSelectChange}
            onRemove={handleRemoval}
          />
        )}

        {currentQuestion === 1 && (
          <Question
            title="Which cuisine are you in the mood for?"
            description="Select as many options as you like"
            placeholder="Select cuisines"
            name="areas"
            options={areas}
            selectedAnswers={formData.areas}
            onChange={handleSelectChange}
            onRemove={handleRemoval}
          />
        )}

        <div className="questionnaire-navigation">
          {currentQuestion !== 0 && (
            <button
              type="button"
              onClick={handleBack}
              className="button-secondary"
            >
              <ArrowLeftIcon size={18} aria-hidden="true" /> Back
            </button>
          )}

          {currentQuestion === totalQuestions - 1 ? (
            <button
              type="submit"
              key="submit"
              disabled={
                formData.categories.length === 0 && formData.areas.length === 0
              }
              className="button-primary"
            >
              Submit
            </button>
          ) : (
            <button
              type="button"
              key="next"
              onClick={handleNext}
              className="button-primary questionnaire-next-button"
            >
              Next <ArrowRightIcon size={18} aria-hidden="true" />
            </button>
          )}
        </div>
      </form>
      <div className="questionnaire-surprise">
        <p className="questionnaire-surprise-text">Not sure what you fancy</p>
        <Link to="#" className="questionnaire-surprise-link">
          <ShuffleIcon size={18} aria-hidden="true" />
          Surprise me with something random
        </Link>
      </div>
    </div>
  );
}
