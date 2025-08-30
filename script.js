async function predictFraud() {
    const amountInput = document.getElementById('amount');
    const predictionText = document.getElementById('prediction-text');
    const confidenceScore = document.getElementById('confidence-score');
    
    const amount = amountInput.value;

    if (!amount) {
        alert("Please enter a transaction amount.");
        return;
    }

    // Prepare data for the API request
    const data = {
        amount: parseFloat(amount)
    };

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            predictionText.textContent = `Result: ${result.prediction}`;
            confidenceScore.textContent = `Confidence: ${result.confidence}%`;
            
            // Highlight based on prediction
            if (result.prediction === "Fraudulent") {
                predictionText.style.color = '#dc3545'; // Red
            } else {
                predictionText.style.color = '#28a745'; // Green
            }

        } else {
            predictionText.textContent = `Error: ${result.error}`;
            predictionText.style.color = '#dc3545';
            confidenceScore.textContent = '';
        }
    } catch (error) {
        predictionText.textContent = 'An error occurred. Please try again.';
        predictionText.style.color = '#dc3545';
        confidenceScore.textContent = '';
        console.error('Error:', error);
    }
}