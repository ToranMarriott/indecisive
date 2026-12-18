import { getRecommendations } from "../../src/services/recommendations";

const mockQuestionnaireAnswers = {
  categories: ["Chicken"],
  areas: ["Italian"],
};

const mockRecommendationResponse = {
  recipes: [
    {
      id: "52780",
      category: "Chicken",
      country: "Italy",
      name: "Potato Gratin with Chicken",
      thumbnail:
        "https://www.themealdb.com/images/media/meals/qwrtut1468418027.jpg",
    },
  ],
};

describe("Recommendations service", () => {
  const mockFetch = vi.fn();

  beforeEach(() => {
    mockFetch.mockReset();
    vi.stubGlobal("fetch", mockFetch);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  test("sends the correct POST request, headers and body", async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: vi.fn().mockResolvedValue({ recipes: [] }),
    });

    await getRecommendations(mockQuestionnaireAnswers);

    expect(mockFetch).toHaveBeenCalledWith(
      "http://127.0.0.1:5000/api/recommendations",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(mockQuestionnaireAnswers),
      },
    );
  });

  test("returns the parsed recipe data", async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: vi.fn().mockResolvedValue(mockRecommendationResponse),
    });

    const result = await getRecommendations(mockQuestionnaireAnswers);

    expect(mockFetch).toHaveBeenCalledWith(
      "http://127.0.0.1:5000/api/recommendations",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(mockQuestionnaireAnswers),
      },
    );

    expect(result).toEqual(mockRecommendationResponse);
  });

  test("throws an error for unsuccessful HTTP responses", async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 500,
    });

    await expect(getRecommendations(mockQuestionnaireAnswers)).rejects.toThrow(
      "Response status: 500. Could not retrieve recommendations.",
    );
  });

  test("propagates network failures", async () => {
    mockFetch.mockRejectedValue(new Error("Network error"));
    await expect(getRecommendations(mockQuestionnaireAnswers)).rejects.toThrow(
      "Network error",
    );
  });
});
