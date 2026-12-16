# Обучение с подкреплением для языковых моделей

**[Открыть интерактивный курс](https://skorp321.github.io/RL-course/)**

Русскоязычный курс для ML-инженеров. В 45 уроках разбираем путь от генерации текста как марковского процесса до PPO, RLHF, DPO, GRPO и обучения агентов. В курс входят математические выводы, симуляторы, задачи с решениями и 10 практикумов на PyTorch.

## Как заниматься

- Начните с [первого урока](https://skorp321.github.io/RL-course/modules/01-rl-foundations/1.1.html) или найдите нужный алгоритм через поиск.
- Для повторения используйте [глоссарий](https://skorp321.github.io/RL-course/reference/glossary.html) и [справочник формул](https://skorp321.github.io/RL-course/reference/formulas.html).
- Для работы без интернета скачайте репозиторий и откройте `HTML-pages-v2/index.html`. Прогресс хранится в браузере. Перенести его можно через экспорт и импорт JSON на главной странице.
- [Скрипты](HTML-pages-v2/practice/pytorch) и [ноутбуки](HTML-pages-v2/practice/notebooks) запускаются отдельно. Нужны Python и PyTorch, для ноутбуков также Jupyter.

## Обновление сайта

При отправке изменений в `main` [GitHub Actions](https://github.com/Skorp321/RL-course/actions/workflows/pages.yml) проверяет внутренние ссылки и публикует готовые страницы из `HTML-pages-v2`. После изменения материалов сборки сначала [пересоберите HTML](HTML-pages-v2/README.md) и сохраните его вместе с исходниками.
