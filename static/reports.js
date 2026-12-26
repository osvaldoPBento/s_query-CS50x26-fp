function downloadReport() {
    // Recebe a lista completa do Flask convertida com segurança para JSON
    const reportLines = {{ report_file | tojson }};
    
    // Junta todas as linhas com quebra de linha
    const textContent = reportLines.join('\n');
    
    // Cria o arquivo na memória do navegador e dispara o download
    const blob = new Blob([textContent], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    
    // Gera um nome com data/hora atual (ex: relatorio_2026-11-11_12-00.txt)
    const now = new Date();
    const timestamp = now.toISOString().slice(0, 16).replace('T', '_').replace(':', '-');
    
    const link = document.createElement('a');
    link.href = url;
    link.download = `relatorio_${timestamp}.txt`;
    document.body.appendChild(link);
    link.click();
    
    // Limpa a memória após o clique
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}