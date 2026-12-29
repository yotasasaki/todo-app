

async function textSend(){
    const text=document.querySelector(".text-area")
    const startTime = performance.now();
    response=await fetch("/api/tts",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({
        text:text.value
    })
    }
    )
    const result=await response.json()
    const endTime = performance.now();
    const elapsedTime = (endTime - startTime) / 1000;
    console.log(elapsedTime)
    console.log(result)
    const audio = new Audio(
    "data:audio/wav;base64," + result.audio_base64
    )



    audio.play();

}
