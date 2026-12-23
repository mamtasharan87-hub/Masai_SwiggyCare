from pathlib import Path
import json
from src.agent import run_agent
from src.memory import Memory
from src.tools import get_order_details,check_delay_compensation
R=Path(__file__).resolve().parents[1]
SCRIPT=[
'Hi, I am Aarav from Pune.',
'My order ORD000266 was very late.',
'Will I get any compensation for it?',
'Also what is the refund timeline for UPI?',
'Can I use two promo codes next time?',
'How do I change my registered mobile number?',
'Do Gold members get free delivery?',
'The app freezes on the cart page.',
'What is the cancellation fee after the restaurant accepts?',
'Is Cash on Delivery allowed for a 2500 rupee order?',
'Remind me which order I complained about and what is my name?',
'What did I ask earlier about changing my number?']

def run():
    mem=Memory(); transcript=[]
    for i,msg in enumerate(SCRIPT,1):
        result=run_agent(msg,mem)
        transcript.append({'turn':i,'user':msg,'assistant':result['response'],'tools':result.get('tool_names',[]),'trace':result.get('trace',[]),'buffer_tokens':result.get('memory',{}).get('buffer_tokens',0),'dropped_turns':result.get('memory',{}).get('dropped_turns',0),'recalled_turns':result.get('memory',{}).get('recalled_turns',[])})
    cases=[('ORD000266',104,100),('ORD000047',58,50),('ORD000009',30,50),('ORD000001',29,0),('ORD000002',8,0)]
    scenario=[]
    for oid,delay,credit in cases:
        d=get_order_details(oid); c=check_delay_compensation(oid)
        scenario.append({'order_id':oid,'expected_delay':delay,'actual_delay':d['delay_min'],'expected_credit':credit,'actual_credit':c['compensation_inr'],'pass':d['delay_min']==delay and c['compensation_inr']==credit})
    unknown=run_agent('Please check ORD999999',Memory()); malformed=run_agent('Please check ORD00026',Memory()); policy=run_agent('What is the refund timeline for card payments?',Memory())
    scenario += [{'case':'unknown_order','tool_names':unknown['tool_names'],'response':unknown['response'],'pass':unknown['tool_names']==['get_order_details']}, {'case':'malformed_order','tool_names':malformed['tool_names'],'response':malformed['response'],'pass':malformed['tool_names']==[]}, {'case':'policy_question','tool_names':policy['tool_names'],'response':policy['response'],'pass':'P02' in policy['response']}]
    report={'transcript':transcript,'scenarios':scenario,'scenario_pass_count':sum(x['pass'] for x in scenario),'scenario_count':len(scenario),'buffer_limit_tokens':150,'memory_key_facts':mem.key_facts}
    (R/'models'/'agent_results.json').write_text(json.dumps(report,indent=2)); return report
if __name__=='__main__': print(json.dumps(run(),indent=2))
