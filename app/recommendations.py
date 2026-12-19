
RECOMMENDATIONS = {
    "Cardboard": {
        "status": "Usually Recyclable",
        "status_type": "recyclable",
        "summary": "Clean and dry cardboard is commonly accepted in paper recycling programmes.",
        "steps": [
            "Remove tape, plastic wrapping and other non-paper materials.",
            "Keep the cardboard clean and dry.",
            "Flatten boxes to save collection space.",
            "Place it in the paper or cardboard recycling stream if locally accepted."
        ],
        "caution": "Greasy, wet or heavily food-contaminated cardboard may not be recyclable."
    },

    "Food Organics": {
        "status": "Compostable Where Accepted",
        "status_type": "compostable",
        "summary": "Food scraps can often be processed through composting or organic waste collection.",
        "steps": [
            "Separate food scraps from plastic and other packaging.",
            "Use a home compost system or an approved organic waste collection service.",
            "Follow your local rules for accepted food waste."
        ],
        "caution": "Not every composting facility accepts meat, dairy, oils or cooked food."
    },

    "Glass": {
        "status": "Recyclable Where Accepted",
        "status_type": "recyclable",
        "summary": "Glass bottles and jars are commonly recyclable when accepted by local facilities.",
        "steps": [
            "Empty the container.",
            "Rinse away food or liquid residue.",
            "Separate glass from lids and other materials where required.",
            "Use the designated glass collection point."
        ],
        "caution": "Mirrors, ceramics, window glass and heat-resistant glass may require different disposal methods."
    },

    "Metal": {
        "status": "Usually Recyclable",
        "status_type": "recyclable",
        "summary": "Many metal cans and containers can be recycled through appropriate collection systems.",
        "steps": [
            "Empty the container.",
            "Rinse off remaining food or liquid.",
            "Keep sharp edges safely contained.",
            "Place it in the designated metal recycling stream."
        ],
        "caution": "Metal objects with mixed materials, hazardous residues or electronic components may need special collection."
    },

    "Miscellaneous Trash": {
        "status": "Check Before Disposal",
        "status_type": "conditional",
        "summary": "This category contains mixed or less clearly identifiable waste materials.",
        "steps": [
            "Inspect the object for material labels or recycling symbols.",
            "Separate removable components where safe.",
            "Check whether a local specialist collection programme accepts it.",
            "Use general waste collection only when no suitable recovery option exists."
        ],
        "caution": "The model's category does not identify the exact material composition of an object."
    },

    "Paper": {
        "status": "Usually Recyclable",
        "status_type": "recyclable",
        "summary": "Clean and dry paper is commonly accepted by paper recycling programmes.",
        "steps": [
            "Keep paper dry and free from food residue.",
            "Remove plastic covers and non-paper attachments.",
            "Separate paper according to local collection rules.",
            "Place it in the designated paper recycling bin."
        ],
        "caution": "Greasy paper, laminated paper and some coated paper products may not be accepted."
    },

    "Plastic": {
        "status": "Depends on Plastic Type",
        "status_type": "conditional",
        "summary": "Plastic recyclability depends on its resin type, condition and local recycling facilities.",
        "steps": [
            "Look for the plastic identification code or material label.",
            "Empty and rinse the container.",
            "Separate caps or other components if local rules require it.",
            "Check whether your local facility accepts that plastic type."
        ],
        "caution": "A plastic identification number does not guarantee that the item is accepted for recycling locally."
    },

    "Textile Trash": {
        "status": "Reuse or Special Collection",
        "status_type": "conditional",
        "summary": "Textiles may be reused, donated or sent to specialist textile recovery programmes.",
        "steps": [
            "Check whether the textile can be repaired or reused.",
            "Donate wearable items in suitable condition.",
            "Look for an authorised textile collection programme.",
            "Keep textiles dry before storage or collection."
        ],
        "caution": "Damaged textiles are not necessarily accepted in ordinary household recycling bins."
    },

    "Vegetation": {
        "status": "Compostable Where Accepted",
        "status_type": "compostable",
        "summary": "Plant waste can often be managed through composting or green waste collection.",
        "steps": [
            "Separate plant material from plastic and other contaminants.",
            "Chop larger branches or plant pieces if needed.",
            "Use a suitable composting system or green waste collection service.",
            "Follow local rules for garden and plant waste."
        ],
        "caution": "Invasive plants, diseased vegetation and treated plant material may need special handling."
    }
}


def get_recommendation(category, confidence=None):

    recommendation = RECOMMENDATIONS.get(
        category,
        {
            "status": "Manual Verification Needed",
            "status_type": "conditional",
            "summary": "The predicted category is not recognised.",
            "steps": [
                "Inspect the material manually.",
                "Check local waste collection guidance."
            ],
            "caution": "Do not rely on an unknown prediction for disposal decisions."
        }
    ).copy()

    # Add confidence-aware warning
    if confidence is not None and confidence < 60:
        recommendation["verification_required"] = True
        recommendation["verification_message"] = (
            "The AI prediction has low confidence. "
            "Please verify the waste material before following "
            "these disposal recommendations."
        )
    else:
        recommendation["verification_required"] = False
        recommendation["verification_message"] = None

    return recommendation
