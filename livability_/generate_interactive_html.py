import pandas as pd
import json

# Read the full dataset
df = pd.read_csv('All Scores Final.csv')

# Select only the columns we need for the interactive calculations
columns_needed = [
    'suburb', 'weekly_rent', 'nearest_secondary_school_rank_2024',
    'count_secondary_schools_within_1_5km', 'count_within_1_5km_commercial_areas',
    'count_within_1_5km_dining_entertainment', 'count_within_1_5km_healthcare_facilities',
    'count_within_1_5km_recreation_facilities', 'count_within_1_5km_transport_hubs',
    'count_within_1_5km_essential_services', 'count_within_1_5km_education_facilities',
    'pop_density_p_km2', 'Median_tot_hhd_inc_weekly', 'crime_rate_2025',
    'families_penalty', 'young_prof_penalty'
]

df_filtered = df[columns_needed].copy()

# Convert to JSON
data_json = df_filtered.to_dict('records')

# Create the HTML file with embedded data
html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interactive Livability Recommendations</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
        }}
        .header p {{
            margin: 10px 0 0 0;
            font-size: 1.2em;
            opacity: 0.9;
        }}
        .main-content {{
            display: flex;
            min-height: 600px;
        }}
        .sidebar {{
            width: 320px;
            background: #f8f9fa;
            padding: 20px;
            border-right: 1px solid #dee2e6;
            overflow-y: auto;
        }}
        .content {{
            flex: 1;
            padding: 20px;
            overflow-y: auto;
        }}
        .audience-selector {{
            margin-bottom: 30px;
        }}
        .audience-selector select {{
            width: 100%;
            padding: 10px;
            border: 2px solid #667eea;
            border-radius: 5px;
            font-size: 16px;
        }}
        .slider-group {{
            margin-bottom: 25px;
        }}
        .slider-group label {{
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #333;
        }}
        .slider-group input[type="range"] {{
            width: 100%;
            margin-bottom: 5px;
        }}
        .slider-value {{
            font-size: 14px;
            color: #666;
            text-align: right;
        }}
        .weight-total {{
            background: #e9ecef;
            padding: 15px;
            border-radius: 5px;
            margin-top: 20px;
            text-align: center;
        }}
        .weight-total.warning {{
            background: #fff3cd;
            border: 1px solid #ffeaa7;
        }}
        .results-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        .results-table th,
        .results-table td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #dee2e6;
        }}
        .results-table th {{
            background-color: #f8f9fa;
            font-weight: 600;
        }}
        .results-table tr:hover {{
            background-color: #f8f9fa;
        }}
        .reset-btn {{
            background: #dc3545;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin-top: 20px;
            width: 100%;
        }}
        .reset-btn:hover {{
            background: #c82333;
        }}
        .loading {{
            text-align: center;
            padding: 50px;
            color: #666;
        }}
        .chart-container {{
            margin-top: 30px;
        }}
        .chart {{
            height: 300px;
            margin-bottom: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Interactive Livability Recommendations</h1>
            <p>Adjust weightings to calculate new livability scores dynamically!</p>
        </div>
        
        <div class="main-content">
            <div class="sidebar">
                <div class="audience-selector">
                    <label for="audience">Target Audience:</label>
                    <select id="audience" onchange="updateInterface()">
                        <option value="families">Families with Children</option>
                        <option value="seniors">Seniors & Retirees</option>
                        <option value="young_professionals">Young Professionals</option>
                    </select>
                </div>
                
                <div id="sliders-container">
                    <!-- Sliders will be generated here -->
                </div>
                
                <div class="weight-total" id="weight-total">
                    <strong>Total Weight: <span id="total-weight">1.00</span></strong>
                </div>
                
                <button class="reset-btn" onclick="resetWeights()">Reset to Default Weights</button>
            </div>
            
            <div class="content">
                <div id="loading" class="loading">
                    <h3>Loading full dataset...</h3>
                    <p>Processing all suburbs and calculating scores.</p>
                </div>
                
                <div id="results" style="display: none;">
                    <h2>Top 20 Suburbs</h2>
                    <div id="results-table-container"></div>
                    
                    <div class="chart-container">
                        <h3>Score Distribution</h3>
                        <div id="score-chart" class="chart"></div>
                        
                        <h3>Weight Distribution</h3>
                        <div id="weight-chart" class="chart"></div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Raw data from All Scores Final.csv
        const rawDataset = {json.dumps(data_json)};

        // Default weights based on your current logic
        const defaultWeights = {{
            families: {{
                'School Quality': 0.30,
                'Safety': 0.15,
                'Affordability': 0.15,
                'School Accessibility': 0.10,
                'Healthcare': 0.08,
                'Commercial Areas': 0.08,
                'Recreation': 0.06,
                'Transport': 0.04,
                'Essential Services': 0.04
            }},
            seniors: {{
                'Healthcare': 0.35,
                'Convenience': 0.20,
                'Quiet Living': 0.25,
                'Affordability': 0.20
            }},
            young_professionals: {{
                'Affordability': 0.45,
                'Transport': 0.25,
                'Entertainment': 0.20,
                'Commercial Areas': 0.10
            }}
        }};

        let currentWeights = JSON.parse(JSON.stringify(defaultWeights));
        let currentAudience = 'families';

        // Initialize the interface
        function init() {{
            updateInterface();
            calculateScores();
            setTimeout(() => {{
                document.getElementById('loading').style.display = 'none';
                document.getElementById('results').style.display = 'block';
            }}, 500);
        }}

        // Update the interface based on selected audience
        function updateInterface() {{
            currentAudience = document.getElementById('audience').value;
            const container = document.getElementById('sliders-container');
            container.innerHTML = '';

            const weights = currentWeights[currentAudience];
            
            Object.keys(weights).forEach(factor => {{
                const sliderGroup = document.createElement('div');
                sliderGroup.className = 'slider-group';
                
                const factorId = factor.replace(/\\s+/g, '_').toLowerCase();
                
                sliderGroup.innerHTML = `
                    <label for="${{factorId}}">${{factor}}</label>
                    <input type="range" 
                           id="${{factorId}}" 
                           min="0" 
                           max="0.6" 
                           step="0.01" 
                           value="${{weights[factor]}}" 
                           oninput="updateWeight('${{factor}}', this.value); updateSliderDisplay('${{factorId}}', this.value); updateTotalWeight(); calculateScores();">
                    <div class="slider-value" id="${{factorId}}_value">${{(weights[factor] * 100).toFixed(0)}}%</div>
                `;
                
                container.appendChild(sliderGroup);
            }});
            
            updateTotalWeight();
        }}

        // Update slider display
        function updateSliderDisplay(factorId, value) {{
            document.getElementById(factorId + '_value').textContent = (parseFloat(value) * 100).toFixed(0) + '%';
        }}

        // Update a specific weight
        function updateWeight(factor, value) {{
            currentWeights[currentAudience][factor] = parseFloat(value);
        }}

        // Update the total weight display
        function updateTotalWeight() {{
            const total = Object.values(currentWeights[currentAudience]).reduce((sum, weight) => sum + weight, 0);
            const totalElement = document.getElementById('total-weight');
            const container = document.getElementById('weight-total');
            
            totalElement.textContent = total.toFixed(2);
            
            if (Math.abs(total - 1.0) > 0.01) {{
                container.className = 'weight-total warning';
            }} else {{
                container.className = 'weight-total';
            }}
        }}

        // Calculate scores based on current weights using raw data
        function calculateScores() {{
            const weights = currentWeights[currentAudience];
            
            // Calculate scores for each suburb
            rawDataset.forEach(suburb => {{
                let score = 0;
                
                if (currentAudience === 'families') {{
                    const schoolQuality = Math.max(0, (100 - suburb.nearest_secondary_school_rank_2024) / 100);
                    const safety = Math.max(0, 1 - suburb.crime_rate_2025 / 20000);
                    const affordability = Math.max(0, 1 - suburb.weekly_rent / 2000);
                    const schoolAccess = Math.min(1, suburb.count_secondary_schools_within_1_5km / 5000);
                    const healthcare = Math.min(1, suburb.count_within_1_5km_healthcare_facilities / 25000);
                    const commercial = Math.min(1, suburb.count_within_1_5km_commercial_areas / 80000);
                    const recreation = Math.min(1, suburb.count_within_1_5km_recreation_facilities / 12000);
                    const transport = Math.min(1, suburb.count_within_1_5km_transport_hubs / 130000);
                    const essential = Math.min(1, suburb.count_within_1_5km_essential_services / 35000);
                    
                    score = schoolQuality * weights['School Quality'] * 100 +
                           safety * weights['Safety'] * 100 +
                           affordability * weights['Affordability'] * 100 +
                           schoolAccess * weights['School Accessibility'] * 100 +
                           healthcare * weights['Healthcare'] * 100 +
                           commercial * weights['Commercial Areas'] * 100 +
                           recreation * weights['Recreation'] * 100 +
                           transport * weights['Transport'] * 100 +
                           essential * weights['Essential Services'] * 100;
                    
                    const penalty = suburb.families_penalty || 0;
                    score = score * (1 - penalty);
                    
                }} else if (currentAudience === 'seniors') {{
                    let healthcareScore = 0;
                    if (suburb.count_within_1_5km_healthcare_facilities === 0) {{
                        healthcareScore = 0;
                    }} else {{
                        healthcareScore = Math.log10(suburb.count_within_1_5km_healthcare_facilities + 1) / Math.log10(25000);
                    }}
                    
                    const convenience = Math.min(1, (suburb.count_within_1_5km_commercial_areas + 
                                       suburb.count_within_1_5km_dining_entertainment + 
                                       suburb.count_within_1_5km_transport_hubs + 
                                       suburb.count_within_1_5km_essential_services) / 700000);
                    
                    let quietScore = 0;
                    if (suburb.pop_density_p_km2 <= 500) quietScore = 1.0;
                    else if (suburb.pop_density_p_km2 <= 1000) quietScore = 0.8;
                    else if (suburb.pop_density_p_km2 <= 2000) quietScore = 0.6;
                    else quietScore = 0.2;
                    
                    const affordability = Math.max(0, 1 - suburb.weekly_rent / 2000);
                    
                    score = healthcareScore * weights['Healthcare'] * 100 +
                           convenience * weights['Convenience'] * 100 +
                           quietScore * weights['Quiet Living'] * 100 +
                           affordability * weights['Affordability'] * 100;
                    
                }} else if (currentAudience === 'young_professionals') {{
                    const affordability = Math.max(0, 1 - suburb.weekly_rent / 2000);
                    const transport = Math.min(1, suburb.count_within_1_5km_transport_hubs / 130000);
                    const entertainment = Math.min(1, suburb.count_within_1_5km_dining_entertainment / 450000);
                    const commercial = Math.min(1, suburb.count_within_1_5km_commercial_areas / 80000);
                    
                    score = affordability * weights['Affordability'] * 100 +
                           transport * weights['Transport'] * 100 +
                           entertainment * weights['Entertainment'] * 100 +
                           commercial * weights['Commercial Areas'] * 100;
                    
                    const penalty = suburb.young_prof_penalty || 0;
                    score = score * (1 - penalty);
                }}
                
                suburb.calculated_score = Math.max(0, Math.min(100, score));
            }});
            
            // Sort by calculated score (highest first)
            rawDataset.sort((a, b) => b.calculated_score - a.calculated_score);
            
            // Update display
            updateResultsTable();
            updateCharts();
        }}

        // Update the results table
        function updateResultsTable() {{
            const top20 = rawDataset.slice(0, 20);
            const container = document.getElementById('results-table-container');
            
            let tableHTML = '<table class="results-table"><thead><tr>';
            tableHTML += '<th>Rank</th><th>Suburb</th><th>Rent</th><th>Score</th>';
            
            if (currentAudience === 'families') {{
                tableHTML += '<th>School Rank</th><th>Crime Rate</th><th>Healthcare</th><th>Schools</th>';
            }} else if (currentAudience === 'seniors') {{
                tableHTML += '<th>Healthcare</th><th>Convenience</th><th>Density</th><th>Rent</th>';
            }} else {{
                tableHTML += '<th>Transport</th><th>Entertainment</th><th>Commercial</th><th>Income</th>';
            }}
            
            tableHTML += '</tr></thead><tbody>';
            
            top20.forEach((suburb, index) => {{
                tableHTML += '<tr>';
                tableHTML += `<td>${{index + 1}}</td>`;
                tableHTML += `<td>${{suburb.suburb}}</td>`;
                tableHTML += `<td>$${{suburb.weekly_rent.toFixed(0)}}</td>`;
                tableHTML += `<td>${{suburb.calculated_score.toFixed(1)}}</td>`;
                
                if (currentAudience === 'families') {{
                    tableHTML += `<td>${{suburb.nearest_secondary_school_rank_2024.toFixed(1)}}</td>`;
                    tableHTML += `<td>${{suburb.crime_rate_2025.toLocaleString()}}</td>`;
                    tableHTML += `<td>${{suburb.count_within_1_5km_healthcare_facilities.toLocaleString()}}</td>`;
                    tableHTML += `<td>${{suburb.count_secondary_schools_within_1_5km.toLocaleString()}}</td>`;
                }} else if (currentAudience === 'seniors') {{
                    tableHTML += `<td>${{suburb.count_within_1_5km_healthcare_facilities.toLocaleString()}}</td>`;
                    const convenience = suburb.count_within_1_5km_commercial_areas + suburb.count_within_1_5km_dining_entertainment + suburb.count_within_1_5km_transport_hubs + suburb.count_within_1_5km_essential_services;
                    tableHTML += `<td>${{convenience.toLocaleString()}}</td>`;
                    tableHTML += `<td>${{suburb.pop_density_p_km2.toFixed(0)}}</td>`;
                    tableHTML += `<td>$$${{suburb.weekly_rent.toFixed(0)}}</td>`;
                }} else {{
                    tableHTML += `<td>${{suburb.count_within_1_5km_transport_hubs.toLocaleString()}}</td>`;
                    tableHTML += `<td>${{suburb.count_within_1_5km_dining_entertainment.toLocaleString()}}</td>`;
                    tableHTML += `<td>${{suburb.count_within_1_5km_commercial_areas.toLocaleString()}}</td>`;
                    tableHTML += `<td>$$${{suburb.Median_tot_hhd_inc_weekly.toFixed(0)}}</td>`;
                }}
                
                tableHTML += '</tr>';
            }});
            
            tableHTML += '</tbody></table>';
            container.innerHTML = tableHTML;
        }}

        // Update the charts
        function updateCharts() {{
            const scores = rawDataset.map(s => s.calculated_score);
            const weights = currentWeights[currentAudience];
            
            // Score distribution chart
            Plotly.newPlot('score-chart', [{{
                x: scores,
                type: 'histogram',
                nbinsx: 20,
                marker: {{color: '#667eea'}}
            }}], {{
                title: 'Livability Score Distribution',
                xaxis: {{title: 'Score'}},
                yaxis: {{title: 'Number of Suburbs'}},
                margin: {{t: 40, b: 40, l: 40, r: 40}}
            }});
            
            // Weight distribution chart
            const weightData = Object.entries(weights).map(([key, value]) => ({{
                labels: key,
                values: value,
                text: `${{(value * 100).toFixed(0)}}%`
            }}));
            
            Plotly.newPlot('weight-chart', [{{
                values: weightData.map(d => d.values),
                labels: weightData.map(d => d.labels),
                type: 'pie',
                textinfo: 'label+percent',
                marker: {{colors: ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe', '#43e97b', '#38f9d7', '#ffecd2']}}
            }}], {{
                title: 'Weight Distribution',
                margin: {{t: 40, b: 40, l: 40, r: 40}}
            }});
        }}

        // Reset weights to default
        function resetWeights() {{
            currentWeights = JSON.parse(JSON.stringify(defaultWeights));
            updateInterface();
            calculateScores();
        }}

        // Initialize when page loads
        window.onload = init;
    </script>
</body>
</html>'''

# Write the HTML file
with open('interactive_livability_complete.html', 'w') as f:
    f.write(html_content)

print("✅ Generated interactive_livability_complete.html")
print("📊 Included all {} suburbs from your dataset".format(len(df)))
print("🎯 The file now uses raw data and calculates scores dynamically")
print("📂 Open 'interactive_livability_complete.html' in your browser to use it!")

