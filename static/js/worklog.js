

async function worklogGet(){
    const year=document.querySelector("#year").value
    const month=document.querySelector("#month").value
    
    const response=await fetch(`/api/worklog/?year=${year}&month=${month}`)
    
    const result=await response.json()
    const worklogList1 = document.querySelector("#worklog-list1");
    const worklogList2 = document.querySelector("#worklog-list2");
    console.log(result)
    worklogList1.innerHTML = "";
    worklogList2.innerHTML = "";

    let currentDate = "";

    const html=result.map(todo=>`<li>${todo.title} (拠点:${todo.project_name})</li>`).join()
    worklogList1.innerHTML=html
    
    result.forEach(todo => {

    const date = todo.completed_at.split("T")[0];

    if (currentDate !== date) {
        worklogList2.innerHTML += `<h3>${date}</h3>`;
        currentDate = date;
    }

    worklogList2.innerHTML += `<li>${todo.title}</li>`;

    });

    /*
     const groupedTodos = {};

        result.forEach(todo => {

            // completed_atから日付部分を取得
            const date = todo.completed_at.split("T")[0];

            // 日付の箱がなければ作成
            if (!groupedTodos[date]) {
                groupedTodos[date] = [];
            }

            // 該当する日付の箱にTodoを追加
            groupedTodos[date].push(todo);

        });

        // ④ HTMLに描画
        const worklogList = document.querySelector("#worklog-list");

        worklogList.innerHTML = "";

        // 日付を降順（新しい順）に並べる
        Object.keys(groupedTodos)
            .sort((a, b) => a.localeCompare(b))
            .forEach(date => {

                const todos = groupedTodos[date];

                // Todo一覧のHTMLを作成
                const todoHTML = todos.map(todo => `
                    <li>${todo.title}</li>
                `).join("");

                // 日付ごとのHTMLを追加
                worklogList.innerHTML += `
                    <div class="worklog-day">
                        <h3>${date}</h3>
                        <ul>
                            ${todoHTML}
                        </ul>
                    </div>
                `;

            });
    */
}
