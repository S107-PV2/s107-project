// Buscando id's no html
const form = document.getElementById('guess-form');
const feedback = document.getElementById('feedback');
const answerInput = document.getElementById('answer');
const current_streak = document.getElementById('current_streak');
const best_streak = document.getElementById('best_streak');

// Função para atualizar streaks do Redis
async function updateStreaks() {
  try {
    const res = await fetch('/redis/streak');
    const data = await res.json();
    current_streak.textContent = `Pontos: ${data.current_streak || 0}`;
    best_streak.textContent = `Melhor tentativa: ${data.best_streak || 0}`;
  } catch (err) {
    console.error("Erro ao buscar streaks:", err);
    current_streak.textContent = `Pontos: 0`;
    best_streak.textContent = `Melhor tentativa: 0`;
  }
}

// Função é executada ao carregar a página
addEventListener("DOMContentLoaded", async (event) => {
  // Atualiza streaks do Redis
  await updateStreaks();

  // Adicionando sugestões no input
  const countries_datalist = document.getElementById("suggestions");
  try {
    const res = await fetch('/get_names');
    const data = await res.json();
    data.forEach(name => {
      const option = document.createElement("option");
      option.value = name;
      countries_datalist.appendChild(option);
    });
  } catch (err) {
    console.error("Erro ao buscar países:", err);
  }
});

// Ao enviar o formulário
form.addEventListener('submit', async (e) => {
  e.preventDefault();

  // Pega os dados do formulário
  const formData = new FormData(form);
  const answer = { answer: formData.get('answer') };

  // JSON enviado pro FastAPI
  try {
    const res = await fetch('/guess', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(answer),
    });

    const data = await res.json();
    
    if (data.is_guess_correct) {
      // Atualiza streak do Redis
      current_streak.textContent = `Pontos: ${data.current_streak}`;
      best_streak.textContent = `Melhor tentativa: ${data.best_streak}`;
      
      swal({
        title: "Parabéns!",
        text: "Você acertou o país.",
        icon: "success",
      })
      .then(_ => {
        window.location.reload();
      });

    } else {
      // Atualiza streak do Redis
      current_streak.textContent = `Pontos: ${data.current_streak}`;
      best_streak.textContent = `Melhor tentativa: ${data.best_streak}`;

      swal({
        title: "Errooou!",
        text: "A resposta correta era " + data.correct_flag,
        icon: "error",
      })
      .then(_ => {
        window.location.reload();
      });
    }
  } catch (err) {
    console.error("Erro ao enviar resposta:", err);
    swal({
      title: "Erro!",
      text: "Ocorreu um erro ao processar sua resposta.",
      icon: "error",
    });
  }
});