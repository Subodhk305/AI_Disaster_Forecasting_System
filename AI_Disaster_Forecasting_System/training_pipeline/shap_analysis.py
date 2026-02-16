"""SHAP Explainability Analysis"""
import shap
import matplotlib.pyplot as plt

def analyze_shap_values(model, X_test):
    """Generate SHAP explanations"""
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test)
    
    # Summary plot
    shap.summary_plot(shap_values, X_test, show=False)
    plt.savefig("../results/shap_summary.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    return shap_values