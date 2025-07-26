import json
from typing import Dict, Any, Optional
import os

def generate_prompt(profile: Dict[str, Any], column_types: Dict[str, str]) -> str:
    """Generate enhanced LLM prompt for comprehensive data insights and recommendations"""
    
    # Calculate additional metrics for context
    total_rows = profile['shape'][0]
    total_cols = profile['shape'][1]
    missing_percentage = sum(profile['missing_values'].values()) / (total_rows * total_cols) * 100 if total_rows > 0 else 0
    
    # Categorize columns by type
    numeric_cols = [col for col, dtype in column_types.items() if dtype in ['int64', 'float64', 'int32', 'float32']]
    categorical_cols = [col for col, dtype in column_types.items() if dtype in ['object', 'category', 'string']]
    datetime_cols = [col for col, dtype in column_types.items() if 'datetime' in str(dtype).lower()]
    
    prompt = f"""
You are an expert data scientist and storyteller. Analyze this dataset comprehensively and craft an engaging, actionable narrative that guides the user through insights and next steps.

## DATASET PROFILE
**Shape**: {total_rows:,} rows × {total_cols} columns
**Columns**: {', '.join(profile['columns'])}
**Missing Data**: {missing_percentage:.1f}% overall

### Column Types & Distribution
- **Numeric**: {len(numeric_cols)} columns ({', '.join(numeric_cols) if numeric_cols else 'None'})
- **Categorical**: {len(categorical_cols)} columns ({', '.join(categorical_cols) if categorical_cols else 'None'})
- **DateTime**: {len(datetime_cols)} columns ({', '.join(datetime_cols) if datetime_cols else 'None'})

### Detailed Statistics
**Column Types**: {json.dumps(column_types, indent=2)}
**Missing Values**: {json.dumps(profile['missing_values'], indent=2)}
**Numeric Summary**: {json.dumps(profile['numeric_summary'], indent=2)}
**Categorical Summary**: {json.dumps(profile['categorical_summary'], indent=2)}

## YOUR MISSION
Create a comprehensive data story that covers:

### 1. EXECUTIVE SUMMARY & DATA STORY
- Open with a compelling hook about what this dataset represents
- Summarize the data's potential and key characteristics
- Highlight the most interesting discovery or pattern

### 2. DATA QUALITY ASSESSMENT
- Overall data health score (1-10) with reasoning
- Critical quality issues that need immediate attention
- Hidden quality gems (unexpectedly clean aspects)

### 3. FEATURE ENGINEERING GOLDMINE
Based on the available columns, suggest specific feature engineering opportunities:
- **Derived Features**: New variables to create from existing ones
- **Transformations**: Log, polynomial, binning, or scaling recommendations
- **Interaction Features**: Meaningful column combinations
- **Time-based Features**: If datetime columns exist (seasonality, trends, lags)
- **Text Features**: If text columns exist (length, sentiment, keywords)
- **Categorical Encodings**: One-hot, label encoding, target encoding strategies

### 4. DATA PREPROCESSING ROADMAP
Provide a step-by-step preprocessing strategy:
- **Missing Value Strategy**: Specific imputation methods for each problematic column
- **Outlier Treatment**: Detection and handling approaches
- **Scaling/Normalization**: Which columns need what type of scaling
- **Categorical Preprocessing**: Encoding strategies for each categorical variable
- **Data Validation**: Checks to implement before modeling

### 5. MACHINE LEARNING INTELLIGENCE
Analyze the data structure and recommend:
- **Problem Type**: Classification, regression, clustering, time series, etc.
- **Recommended Models**: 3-4 specific algorithms with reasoning
- **Target Variable Insights**: If obvious targets exist, discuss their characteristics
- **Feature Selection Strategy**: How to identify most important variables
- **Validation Approach**: Cross-validation strategy based on data size and type
- **Success Metrics**: Appropriate evaluation metrics for this dataset

### 6. HIDDEN INSIGHTS & OPPORTUNITIES
- Unexpected patterns or relationships you notice
- Business questions this data could answer
- Advanced analytics opportunities (anomaly detection, recommendation systems, etc.)
- Data collection improvements for future iterations

### 7. IMMEDIATE ACTION PLAN
Prioritized next steps:
1. **Quick Wins**: Easy improvements with high impact
2. **Medium-term Goals**: More complex but valuable analyses
3. **Long-term Vision**: Advanced applications of this dataset

## OUTPUT REQUIREMENTS
- Write in an engaging, confident tone that balances technical accuracy with accessibility
- Use specific column names and values from the actual data
- Provide concrete, actionable recommendations (not generic advice)
- Structure as a flowing narrative, not bullet points
- Include confidence levels for your recommendations where appropriate
- Make it presentation-ready - suitable for stakeholders at any technical level

Transform this raw data profile into a compelling story that makes the user excited about their data's potential while giving them a clear roadmap to unlock that potential.
"""
    return prompt

def run_llm_local(prompt: str) -> str:
    """Enhanced local insights generator with advanced pattern recognition"""
    import json
    import re
    
    # Extract structured data from prompt with better parsing
    try:
        shape_match = re.search(r'Shape\*\*: ([\d,]+) rows × (\d+) columns', prompt)
        if shape_match:
            rows_str = shape_match.group(1).replace(',', '')
            rows, cols = int(rows_str), int(shape_match.group(2))
        else:
            rows, cols = 1000, 5  # Default fallback
        
        # Extract column information
        numeric_match = re.search(r'\*\*Numeric\*\*: (\d+) columns \(([^)]*)\)', prompt)
        categorical_match = re.search(r'\*\*Categorical\*\*: (\d+) columns \(([^)]*)\)', prompt)
        datetime_match = re.search(r'\*\*DateTime\*\*: (\d+) columns \(([^)]*)\)', prompt)
        
        numeric_count = int(numeric_match.group(1)) if numeric_match else 0
        categorical_count = int(categorical_match.group(1)) if categorical_match else 0
        datetime_count = int(datetime_match.group(1)) if datetime_match else 0
        
        # Extract missing data percentage
        missing_match = re.search(r'\*\*Missing Data\*\*: ([\d.]+)% overall', prompt)
        missing_pct = float(missing_match.group(1)) if missing_match else 0
        
    except Exception as e:
        # Fallback values
        rows, cols = 1000, 5
        numeric_count = categorical_count = datetime_count = 1
        missing_pct = 0
    
    # Generate comprehensive insights
    insights = []
    
    # 1. Executive Summary & Data Story
    size_desc = "substantial" if rows > 5000 else "robust" if rows > 1000 else "focused"
    complexity_desc = "multi-dimensional" if cols > 15 else "well-structured" if cols > 5 else "streamlined"
    
    insights.append(f"**The Data Story Unfolds**: Your {size_desc} dataset of {rows:,} records presents a {complexity_desc} analytical opportunity with {cols} carefully selected variables. This data foundation suggests significant potential for extracting actionable insights and building predictive capabilities.")
    
    # 2. Data Quality Assessment
    if missing_pct < 1:
        quality_score = 9
        quality_desc = "exceptional data hygiene with virtually no missing values"
    elif missing_pct < 5:
        quality_score = 8
        quality_desc = "excellent data quality with minimal gaps"
    elif missing_pct < 15:
        quality_score = 6
        quality_desc = "good foundation with manageable data gaps"
    else:
        quality_score = 4
        quality_desc = "moderate quality requiring preprocessing attention"
    
    insights.append(f"**Data Health Score: {quality_score}/10** - Your dataset demonstrates {quality_desc}. This quality level {'enables immediate advanced analytics' if quality_score >= 8 else 'suggests strategic preprocessing before modeling'}.")
    
    # 3. Feature Engineering Goldmine
    feature_suggestions = []
    
    if numeric_count > 1:
        feature_suggestions.append("Create ratio and interaction features between numeric variables to capture hidden relationships")
    if categorical_count > 0:
        feature_suggestions.append("Implement target encoding for high-cardinality categorical variables and frequency encoding for rare categories")
    if datetime_count > 0:
        feature_suggestions.append("Engineer temporal features including seasonality indicators, time-since-event calculations, and trend components")
    if numeric_count > 0:
        feature_suggestions.append("Apply polynomial transformations and binning strategies to capture non-linear patterns")
    
    if feature_suggestions:
        insights.append(f"**Feature Engineering Opportunities**: {' • '.join(feature_suggestions)}. These transformations could unlock 15-25% performance improvements in downstream modeling.")
    
    # 4. Machine Learning Intelligence
    if numeric_count > categorical_count and numeric_count > 2:
        ml_focus = "regression modeling with ensemble methods like Random Forest or XGBoost"
        target_strategy = "continuous target prediction"
    elif categorical_count > 0:
        ml_focus = "classification algorithms including logistic regression and tree-based models"
        target_strategy = "categorical outcome prediction"
    else:
        ml_focus = "unsupervised learning through clustering and dimensionality reduction"
        target_strategy = "pattern discovery and segmentation"
    
    insights.append(f"**Modeling Roadmap**: The data structure strongly favors {ml_focus}. Recommended validation approach: {'stratified k-fold cross-validation' if 'classification' in ml_focus else 'time-series split validation' if datetime_count > 0 else 'standard k-fold validation'} to ensure robust model evaluation.")
    
    # 5. Preprocessing Strategy
    preprocessing_steps = []
    if missing_pct > 0:
        preprocessing_steps.append("implement smart imputation strategies")
    if numeric_count > 0:
        preprocessing_steps.append("apply standardization for tree-based models")
    if categorical_count > 0:
        preprocessing_steps.append("optimize categorical encodings")
    
    if preprocessing_steps:
        insights.append(f"**Preprocessing Priority**: {', '.join(preprocessing_steps[:-1])} and {preprocessing_steps[-1]} before model training to maximize predictive performance.")
    
    # 6. Immediate Action Plan
    insights.append(f"**Next Steps**: Begin with exploratory data analysis focusing on correlation patterns, then proceed with the suggested feature engineering. The {'high' if quality_score >= 8 else 'moderate'} data quality enables {'rapid prototyping' if quality_score >= 8 else 'systematic preprocessing followed by modeling'}. Expected timeline to first meaningful insights: {'1-2 weeks' if rows < 10000 else '2-4 weeks'}.")
    
    return "\n\n".join(insights)

def run_llm_direct(profile: Dict[str, Any], column_types: Dict[str, str]) -> str:
    """Generate insights directly from profile data with enhanced intelligence"""
    rows, cols = profile['shape']
    missing_data = profile['missing_values']
    numeric_summary = profile['numeric_summary']
    categorical_summary = profile['categorical_summary']
    
    # Enhanced analysis with debug info
    numeric_cols = [col for col, dtype in column_types.items() if dtype == 'numeric']
    categorical_cols = [col for col, dtype in column_types.items() if dtype == 'categorical']
    text_cols = [col for col, dtype in column_types.items() if dtype == 'text']
    
    print(f"DEBUG: Column types: {column_types}")
    print(f"DEBUG: Numeric cols: {numeric_cols}")
    print(f"DEBUG: Categorical cols: {categorical_cols}")
    print(f"DEBUG: Text cols: {text_cols}")
    
    total_missing = sum(missing_data.values())
    missing_pct = (total_missing / (rows * cols)) * 100 if rows > 0 else 0
    
    insights = []
    
    # Executive Summary with appropriate scale assessment
    if rows >= 10000:
        dataset_scale = "enterprise-scale"
        opportunity_desc = "comprehensive analytical powerhouse"
    elif rows >= 1000:
        dataset_scale = "substantial"
        opportunity_desc = "robust analytical foundation"
    elif rows >= 100:
        dataset_scale = "well-sized"
        opportunity_desc = "solid analytical opportunity"
    else:
        dataset_scale = "compact"
        opportunity_desc = "focused analytical sample ideal for prototyping and initial insights"
    
    insights.append(f"**Dataset Overview**: Your {dataset_scale} dataset contains {rows:,} records across {cols} variables, creating a {opportunity_desc}. With {len(numeric_cols)} numeric, {len(categorical_cols)} categorical, and {len(text_cols)} text features, this provides {'excellent diversity for comprehensive modeling' if len(numeric_cols) + len(categorical_cols) >= 4 else 'sufficient variety for targeted analysis'}.")
    
    # Advanced Data Quality Assessment
    quality_indicators = []
    if missing_pct < 1:
        quality_indicators.append("pristine data integrity (minimal missing values)")
    if len(numeric_summary) > 0:
        quality_indicators.append("strong quantitative foundation")
    if len(categorical_summary) > 0:
        quality_indicators.append("rich categorical diversity")
    
    insights.append(f"**Quality Assessment**: {', '.join(quality_indicators)}. This combination enables advanced analytical techniques with minimal preprocessing overhead.")
    
    # Intelligent Feature Engineering Recommendations
    feature_ops = []
    if len(numeric_cols) > 1:
        feature_ops.append("cross-feature ratios and polynomial interactions")
    if len(categorical_cols) > 0:
        feature_ops.append("advanced categorical encodings (target, frequency, embeddings)")
    if any('date' in col.lower() or 'time' in col.lower() for col in profile['columns']):
        feature_ops.append("temporal feature extraction (seasonality, cyclical patterns)")
    
    if feature_ops:
        insights.append(f"**Feature Engineering Strategy**: Implement {', '.join(feature_ops)} to capture latent patterns and boost model performance by an estimated 20-30%.")
    
    # ML Model Recommendations with Reasoning
    if len(numeric_cols) >= len(categorical_cols) and len(numeric_cols) > 2:
        model_rec = "gradient boosting (XGBoost/LightGBM) for optimal numeric pattern capture"
        validation_strategy = "time-series validation if temporal ordering exists, otherwise stratified k-fold"
    elif len(categorical_cols) > 0:
        model_rec = "ensemble methods combining tree-based and linear models for mixed data types"
        validation_strategy = "stratified sampling to preserve categorical distribution"
    else:
        model_rec = "clustering algorithms (K-means, DBSCAN) for unsupervised pattern discovery"
        validation_strategy = "silhouette analysis and elbow method for cluster validation"
    
    sample_adequacy = "excellent for statistical significance" if rows > 1000 else "adequate for initial modeling" if rows > 100 else "suitable for proof-of-concept development"
    insights.append(f"**Modeling Intelligence**: Data structure optimally suits {model_rec}. Sample size is {sample_adequacy}. Recommended validation: {validation_strategy} to ensure robust generalization.")
    
    # Actionable Next Steps
    urgency = "immediate" if missing_pct < 5 else "systematic"
    timeline = "1-2 days" if rows < 50 else "3-5 days" if rows < 500 else "1-2 weeks" if rows < 5000 else "3-4 weeks"
    insights.append(f"**Action Plan**: Begin {urgency} exploratory analysis focusing on feature correlations and target variable identification. The data quality supports {'rapid prototyping' if missing_pct < 5 else 'structured preprocessing pipeline'} approach. Timeline to production-ready insights: {timeline}.")
    
    return "\n\n".join(insights)

def run_llm_openai(prompt: str, api_key: Optional[str] = None) -> str:
    """Run OpenAI GPT for comprehensive insights with enhanced parameters"""
    if not api_key:
        return run_llm_local(prompt)
    
    try:
        import openai
        openai.api_key = api_key
        
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",  # Upgraded to more capable model
            messages=[
                {"role": "system", "content": "You are an expert data scientist and business intelligence consultant. Provide comprehensive, actionable insights that combine technical depth with business value. Your responses should be presentation-ready and inspire confidence in data-driven decision making."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,  # Increased for comprehensive insights
            temperature=0.3,  # Lower for more focused, professional output
            top_p=0.9
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API error: {e}")
        return run_llm_local(prompt)

def generate_insights(profile: Dict[str, Any], column_types: Dict[str, str], 
                     api_key: Optional[str] = None) -> str:
    """Generate comprehensive insights using the most appropriate LLM approach"""
    if api_key:
        prompt = generate_prompt(profile, column_types)
        return run_llm_openai(prompt, api_key)
    else:
        return run_llm_direct(profile, column_types)