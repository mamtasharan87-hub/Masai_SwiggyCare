import re
from src.memory import Memory
from src.tools import get_order_details,check_delay_compensation,predict_refund_risk,search_policy
from src.rag import answer
from src.llm import build_prompt

def run_agent(message,session=None):
    if session is None: session=Memory()
    msg=str(message or '').strip(); trace=[]; tool_names=[]
    if not msg:
        response='Please tell me how I can help.'
        session.add('user',msg); session.add('assistant',response)
        return {'response':response,'trace':trace,'session':session}
    session.add('user',msg)
    found=re.search(r'\bORD\d{6}\b',msg,re.I)
    malformed=(bool(re.search(r'\bORD\d*\b',msg,re.I)) and not found)
    order_id=found.group(0).upper() if found else None
    if malformed:
        response='Please share a valid order ID in the format ORD followed by six digits.'
    elif re.match(r'^(hi|hello|hey|good morning|good afternoon|good evening)\b',msg,re.I):
        name=session.key_facts.get('name','there'); city=session.key_facts.get('city')
        response=f"Hello {name}! Happy to help. How can I assist you today?" if not city else f"Hello {name}! Happy to help. How can I assist you today?"
    elif order_id:
        # Unknown but well-formed ID must trigger exactly one lookup and stop.
        result=get_order_details(order_id); tool_names.append('get_order_details')
        trace.append({'thought':'Validate and look up the supplied order ID.','action':'get_order_details','action_input':{'order_id':order_id},'observation':result})
        if not result.get('ok'):
            response=f"I could not find {order_id}. Please check the order ID and try again."
        else:
            comp=check_delay_compensation(order_id); tool_names.append('check_delay_compensation')
            trace.append({'thought':'Apply the explicit P01 compensation rule to the verified delay.','action':'check_delay_compensation','action_input':{'order_id':order_id},'observation':comp})
            risk=predict_refund_risk(order_id); tool_names.append('predict_refund_risk')
            trace.append({'thought':'Estimate refund-request risk for care triage; this does not decide eligibility.','action':'predict_refund_risk','action_input':{'order_id':order_id},'observation':risk})
            response=f"Order {order_id} was delivered {result['delay_min']} minutes after its promised ETA. Under P01, the compensation is INR {comp['compensation_inr']}. Your refund-risk score is {risk.get('refund_risk_probability',0):.2f}; a high-risk case requires human review."
    elif re.search(r'\b(remind|which order|my name|what is my name)\b',msg,re.I):
        name=session.key_facts.get('name',''); oid=session.key_facts.get('last_order_id','')
        response=f"Your name is {name or 'not yet shared'}, and the order you mentioned is {oid or 'not yet shared'}."
    elif re.search(r'\b(earlier|before|what did i ask)\b',msg,re.I):
        recalled=session.recall(msg,2)
        best=next((r for r in recalled if r['turn'] < session.user_turn_count and ('number' in r['text'].lower() or 'mobile' in r['text'].lower())),None)
        response=f"Earlier, you asked: {best['text']} (turn {best['turn']})." if best else 'I could not find that earlier question in the conversation.'
    elif re.search(r'\b(late|delay|compensation|credit)\b',msg,re.I) and session.last_order_id:
        order_id=session.last_order_id
        result=get_order_details(order_id); tool_names.append('get_order_details')
        trace.append({'thought':'Use the last order ID retained in key facts.','action':'get_order_details','action_input':{'order_id':order_id},'observation':result})
        comp=check_delay_compensation(order_id); tool_names.append('check_delay_compensation')
        trace.append({'thought':'Apply P01 to the remembered order.','action':'check_delay_compensation','action_input':{'order_id':order_id},'observation':comp})
        response=f"Your order {order_id} was delayed by {result.get('delay_min')} minutes. The P01 compensation is INR {comp.get('compensation_inr')} and is credited automatically within 24 hours."
    else:
        result=search_policy(msg); tool_names.append('search_policy')
        trace.append({'thought':'Retrieve the relevant handbook section for this policy question.','action':'search_policy','action_input':{'query':msg},'observation':result})
        policy=answer(msg); response=policy['answer']
    view=session.context_view(); recalled=session.recall(msg,2)
    # Memory and evidence are visible in the prompt context for auditability.
    prompt=build_prompt(msg, f"[MEMORY]\nKEY_FACTS={session.key_facts}\nBUFFER={view['messages']}\nRECALLED={recalled}\nTOOLS={tool_names}")
    session.add('assistant',response)
    return {'response':response,'trace':trace,'tool_names':tool_names,'memory':{'key_facts':session.key_facts,'buffer_tokens':view['tokens'],'dropped_turns':view['dropped_turns'],'recalled_turns':recalled,'prompt':prompt},'session':session}
