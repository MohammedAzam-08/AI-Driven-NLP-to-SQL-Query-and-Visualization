let myChart = null;

// Chart instances
let barChart, lineChart, areaChart;

// Send query to server
function sendQuery() {
  const question = document.getElementById('userInput').value.trim();
  if (!question) {
    alert('Please enter a question.');
    return;
  }

  fetch('/ask-query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question })
  })
    .then(res => res.json())
    .then(data => {
      document.getElementById('resultsContainer').style.display = 'block';
      document.getElementById('sqlQuery').textContent = data.sql_query;

      // Update history
      const li = document.createElement('li');
      li.textContent = question;
      document.getElementById('historyList').appendChild(li);

      // Render table
      const tableHead = document.getElementById('tableHead');
      const tableBody = document.getElementById('tableBody');
      tableHead.innerHTML = '';
      tableBody.innerHTML = '';

      if (data.table_data && data.table_data.length > 0) {
        const headers = Object.keys(data.table_data[0]);
        tableHead.innerHTML = `<tr>${headers.map(h => `<th>${h}</th>`).join('')}</tr>`;
        data.table_data.forEach(row => {
          tableBody.innerHTML += `<tr>${headers.map(h => `<td>${row[h]}</td>`).join('')}</tr>`;
        });
      }

      // Render all charts
      console.log('Chart data received:', data.chart_data);
      if (data.chart_data && data.chart_data.labels && data.chart_data.data) {
      renderCharts(data.chart_data.labels, data.chart_data.data);
      } else {
        console.error('Invalid chart data structure:', data.chart_data);
      }
    })
    .catch(err => {
      console.error(err);
      alert('An error occurred. Please check console.');
    });
}

// Download SQL + CSV
function downloadAll() {
  const zip = new JSZip();

  const sql = document.getElementById('sqlQuery').textContent;
  zip.file('query.sql', sql);

  let csv = '';
  const headers = [...document.querySelectorAll('#tableHead th')].map(th => th.textContent).join(',');
  const rows = [...document.querySelectorAll('#tableBody tr')].map(tr =>
    [...tr.querySelectorAll('td')].map(td => td.textContent).join(',')
  );
  csv += headers + '\n' + rows.join('\n');
  zip.file('data.csv', csv);

  zip.generateAsync({ type: 'blob' }).then(content => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(content);
    a.download = 'query_result.zip';
    a.click();
  });
}

// Download PDF Report
async function downloadPDF() {
  try {
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();
    
    // Get current query from input
    const userQuery = document.getElementById('userInput').value || 'No query provided';
    const sqlQuery = document.getElementById('sqlQuery').textContent || 'No SQL generated';
    
    // PDF styling
    const pageWidth = doc.internal.pageSize.getWidth();
    const margin = 20;
    const contentWidth = pageWidth - (margin * 2);
    
    let yPosition = margin;
    
    // Title
    doc.setFontSize(20);
    doc.setFont(undefined, 'bold');
    doc.text('DataQuery AI - Query Report', margin, yPosition);
    yPosition += 15;
    
    // Date
    doc.setFontSize(10);
    doc.setFont(undefined, 'normal');
    doc.text(`Generated on: ${new Date().toLocaleString()}`, margin, yPosition);
    yPosition += 20;
    
    // User Query
    doc.setFontSize(14);
    doc.setFont(undefined, 'bold');
    doc.text('User Query:', margin, yPosition);
    yPosition += 8;
    
    doc.setFontSize(11);
    doc.setFont(undefined, 'normal');
    const queryLines = doc.splitTextToSize(userQuery, contentWidth);
    doc.text(queryLines, margin, yPosition);
    yPosition += queryLines.length * 5 + 10;
    
    // SQL Query
    doc.setFontSize(14);
    doc.setFont(undefined, 'bold');
    doc.text('Generated SQL:', margin, yPosition);
    yPosition += 8;
    
    doc.setFontSize(10);
    doc.setFont(undefined, 'normal');
    const sqlLines = doc.splitTextToSize(sqlQuery, contentWidth);
    doc.text(sqlLines, margin, yPosition);
    yPosition += sqlLines.length * 4 + 15;
    
    // Check if we need a new page for the chart
    if (yPosition > 200) {
      doc.addPage();
      yPosition = margin;
    }
    
    // Chart
    const chartContainer = document.querySelector('.chart-container');
    if (chartContainer) {
      try {
        const canvas = await html2canvas(chartContainer, {
          backgroundColor: '#0d1117',
          scale: 2,
          useCORS: true
        });
        
        const imgData = canvas.toDataURL('image/png');
        const imgWidth = contentWidth;
        const imgHeight = (canvas.height * imgWidth) / canvas.width;
        
        // Check if chart fits on current page
        if (yPosition + imgHeight > doc.internal.pageSize.getHeight() - margin) {
          doc.addPage();
          yPosition = margin;
        }
        
        doc.setFontSize(14);
        doc.setFont(undefined, 'bold');
        doc.text('Data Visualization:', margin, yPosition);
        yPosition += 8;
        
        doc.addImage(imgData, 'PNG', margin, yPosition, imgWidth, imgHeight);
        yPosition += imgHeight + 15;
      } catch (error) {
        console.error('Error capturing chart:', error);
        doc.setFontSize(12);
        doc.text('Chart could not be captured', margin, yPosition);
        yPosition += 10;
      }
    }
    
    // Check if we need a new page for the table
    if (yPosition > 150) {
      doc.addPage();
      yPosition = margin;
    }
    
    // Table Data
    const tableHead = document.getElementById('tableHead');
    const tableBody = document.getElementById('tableBody');
    
    if (tableHead && tableBody) {
      doc.setFontSize(14);
      doc.setFont(undefined, 'bold');
      doc.text('Data Table:', margin, yPosition);
      yPosition += 8;
      
      // Get table data
      const headers = [...tableHead.querySelectorAll('th')].map(th => th.textContent);
      const rows = [...tableBody.querySelectorAll('tr')].map(tr =>
        [...tr.querySelectorAll('td')].map(td => td.textContent)
      );
      
      if (headers.length > 0 && rows.length > 0) {
        const colWidth = contentWidth / headers.length;
        const rowHeight = 8;
        const tableStartY = yPosition;
        
        // Table headers with borders
        doc.setFontSize(10);
        doc.setFont(undefined, 'bold');
        let xPosition = margin;
        
        // Draw header row
        headers.forEach((header, index) => {
          // Draw cell border
          doc.rect(xPosition, yPosition, colWidth, rowHeight);
          // Add text
          doc.text(header, xPosition + 2, yPosition + 5);
          xPosition += colWidth;
        });
        yPosition += rowHeight;
        
        // Table rows with borders
        doc.setFont(undefined, 'normal');
        rows.forEach((row, rowIndex) => {
          // Check if we need a new page
          if (yPosition + rowHeight > doc.internal.pageSize.getHeight() - margin - 20) {
            doc.addPage();
            yPosition = margin;
            
            // Redraw headers on new page
            doc.setFont(undefined, 'bold');
            xPosition = margin;
            headers.forEach((header, index) => {
              doc.rect(xPosition, yPosition, colWidth, rowHeight);
              doc.text(header, xPosition + 2, yPosition + 5);
              xPosition += colWidth;
            });
            yPosition += rowHeight;
            doc.setFont(undefined, 'normal');
          }
          
          xPosition = margin;
          row.forEach((cell, colIndex) => {
            // Draw cell border
            doc.rect(xPosition, yPosition, colWidth, rowHeight);
            // Add text
            const cellText = cell.length > 15 ? cell.substring(0, 12) + '...' : cell;
            doc.text(cellText, xPosition + 2, yPosition + 5);
            xPosition += colWidth;
          });
          yPosition += rowHeight;
        });
        
        yPosition += 10;
      } else {
        doc.setFontSize(10);
        doc.text('No table data available', margin, yPosition);
        yPosition += 10;
      }
    }
    
    // Footer
    const pageCount = doc.internal.getNumberOfPages();
    for (let i = 1; i <= pageCount; i++) {
      doc.setPage(i);
      doc.setFontSize(8);
      doc.text(`Page ${i} of ${pageCount}`, pageWidth - 30, doc.internal.pageSize.getHeight() - 10);
    }
    
    // Download
    doc.save('DataQuery_Report.pdf');
    
  } catch (error) {
    console.error('Error generating PDF:', error);
    alert('Error generating PDF. Please try again.');
  }
}

// Chart switching function
function showChart(type) {
  console.log('showChart called with type:', type);
  
  // Remove active from all buttons
  document.querySelectorAll('.chart-btn').forEach(btn => btn.classList.remove('active'));
  
  // Add active to clicked button
  const targetButton = document.querySelector(`[data-chart-type="${type}"]`);
  if (targetButton) {
    targetButton.classList.add('active');
  } else {
    console.error('Button not found for type:', type);
  }
  
  // Show/hide charts
  const barChart = document.getElementById('barChart');
  const lineChart = document.getElementById('lineChart');
  const areaChart = document.getElementById('areaChart');
  
  if (barChart && lineChart && areaChart) {
    barChart.style.display = type === 'bar' ? 'block' : 'none';
    lineChart.style.display = type === 'line' ? 'block' : 'none';
    areaChart.style.display = type === 'area' ? 'block' : 'none';
    console.log('Chart visibility updated:', {
      bar: barChart.style.display,
      line: lineChart.style.display,
      area: areaChart.style.display
    });
  } else {
    console.error('Chart canvas elements not found');
  }
}

// Chart switching logic
function initChartButtons() {
  const buttons = document.querySelectorAll('.chart-btn');
  console.log('Initializing chart buttons:', buttons.length);
  
  buttons.forEach(btn => {
    btn.addEventListener('click', function() {
      const chartType = this.dataset.chartType;
      console.log('Chart button clicked:', chartType);
      
      // Remove active from all
      buttons.forEach(b => b.classList.remove('active'));
      // Add active to clicked
      this.classList.add('active');
      
      // Show/hide charts
      const barChart = document.getElementById('barChart');
      const lineChart = document.getElementById('lineChart');
      const areaChart = document.getElementById('areaChart');
      
      if (barChart && lineChart && areaChart) {
        barChart.style.display = chartType === 'bar' ? 'block' : 'none';
        lineChart.style.display = chartType === 'line' ? 'block' : 'none';
        areaChart.style.display = chartType === 'area' ? 'block' : 'none';
        
        console.log('Chart visibility updated:', {
          bar: barChart.style.display,
          line: lineChart.style.display,
          area: areaChart.style.display
        });
      } else {
        console.error('Chart canvas elements not found');
      }
    });
  });
}

// Render charts
function renderCharts(labels, data) {
  console.log('Rendering charts with:', { labels, data });
  
  if (barChart) barChart.destroy();
  if (lineChart) lineChart.destroy();
  if (areaChart) areaChart.destroy();

  // Professional color palette
  const colors = {
    primary: '#58a6ff',
    secondary: '#238636',
    accent: '#f85149',
    warning: '#d29922',
    info: '#1f6feb'
  };

  const gradientColors = [
    'rgba(88, 166, 255, 0.8)',
    'rgba(35, 134, 54, 0.8)',
    'rgba(248, 81, 73, 0.8)',
    'rgba(210, 153, 34, 0.8)',
    'rgba(31, 111, 235, 0.8)'
  ];

  // Check if canvas elements exist
  const barCanvas = document.getElementById('barChart');
  const lineCanvas = document.getElementById('lineChart');
  const areaCanvas = document.getElementById('areaChart');
  
  if (!barCanvas || !lineCanvas || !areaCanvas) {
    console.error('Chart canvas elements not found');
    return;
  }

  // Check if we have valid data
  if (!labels || !data || labels.length === 0 || data.length === 0) {
    console.warn('No chart data available');
    return;
  }

  // Bar Chart
  try {
    barChart = new Chart(barCanvas, {
    type: 'bar',
      data: { 
        labels, 
        datasets: [{ 
          label: 'Data', 
          data, 
          backgroundColor: gradientColors,
          borderColor: colors.primary,
          borderWidth: 2,
          borderRadius: 6,
          borderSkipped: false
        }] 
      },
      options: { 
        responsive: true, 
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, grid: { color: 'rgba(255, 255, 255, 0.1)' }, ticks: { color: '#8b949e' } },
          x: { grid: { display: false }, ticks: { color: '#8b949e' } }
        }
      }
    });
    console.log('Bar chart created successfully');
  } catch (error) {
    console.error('Error creating bar chart:', error);
  }

  // Line Chart
  try {
    lineChart = new Chart(lineCanvas, {
      type: 'line',
      data: { 
        labels, 
        datasets: [{ 
          label: 'Data', 
          data, 
          borderColor: colors.primary,
          backgroundColor: 'rgba(88, 166, 255, 0.1)',
          borderWidth: 3,
          fill: false,
          tension: 0.4,
          pointBackgroundColor: colors.primary,
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointRadius: 6,
          pointHoverRadius: 8
        }] 
      },
      options: { 
        responsive: true, 
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, grid: { color: 'rgba(255, 255, 255, 0.1)' }, ticks: { color: '#8b949e' } },
          x: { grid: { display: false }, ticks: { color: '#8b949e' } }
        }
      }
    });
    console.log('Line chart created successfully');
  } catch (error) {
    console.error('Error creating line chart:', error);
  }

  // Area Chart
  try {
    areaChart = new Chart(areaCanvas, {
    type: 'line',
      data: { 
        labels, 
        datasets: [{ 
          label: 'Data', 
          data, 
          borderColor: colors.primary,
          backgroundColor: 'rgba(88, 166, 255, 0.2)',
          borderWidth: 2,
          fill: true,
          tension: 0.4,
          pointBackgroundColor: colors.primary,
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointRadius: 4,
          pointHoverRadius: 6
        }] 
      },
      options: { 
        responsive: true, 
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          y: { beginAtZero: true, grid: { color: 'rgba(255, 255, 255, 0.1)' }, ticks: { color: '#8b949e' } },
          x: { grid: { display: false }, ticks: { color: '#8b949e' } }
        }
      }
    });
    console.log('Area chart created successfully');
  } catch (error) {
    console.error('Error creating area chart:', error);
  }

  // Show bar chart by default
  setTimeout(() => {
  showChart('bar');
  }, 100);
}

// Global test function for debugging
window.testCharts = function() {
  console.log('Testing chart functionality...');
  console.log('Bar chart element:', document.getElementById('barChart'));
  console.log('Line chart element:', document.getElementById('lineChart'));
  console.log('Area chart element:', document.getElementById('areaChart'));
  
  // Test button clicks directly
  const barBtn = document.querySelector('[data-chart-type="bar"]');
  const lineBtn = document.querySelector('[data-chart-type="line"]');
  const areaBtn = document.querySelector('[data-chart-type="area"]');
  
  if (barBtn) barBtn.click();
  setTimeout(() => lineBtn && lineBtn.click(), 1000);
  setTimeout(() => areaBtn && areaBtn.click(), 2000);
  setTimeout(() => barBtn && barBtn.click(), 3000);
};

// Initialize buttons after DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  console.log('Chart.js available:', typeof Chart !== 'undefined');
  console.log('showChart function available:', typeof showChart !== 'undefined');
  
  // Initialize chart buttons
  initChartButtons();
  
  // Test chart buttons
  const chartButtons = document.querySelectorAll('.chart-btn');
  console.log('Found chart buttons:', chartButtons.length);
  chartButtons.forEach((btn, index) => {
    console.log(`Button ${index}:`, btn.textContent, 'data-chart-type:', btn.dataset.chartType);
  });
  
  // Make test function available globally
  window.testCharts = testCharts;
  
  console.log('Chart functionality initialized. Use testCharts() to test manually.');
});
